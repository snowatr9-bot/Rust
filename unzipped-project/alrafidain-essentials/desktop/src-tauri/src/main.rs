// Desktop shell: owns the Python process; the interface and engines are the existing application.
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::path::{Path, PathBuf};
use std::process::{Child, Command, Stdio};
use std::sync::Mutex;
use std::time::{Duration, Instant};
use tauri::{webview::DownloadEvent, Manager, RunEvent, Url, WebviewUrl, WebviewWindowBuilder};

struct Backend(Mutex<Option<Child>>);

// Windows resource paths arrive as \\?\C:\..., where "/" is not a separator and Python cannot use them.
fn plain(path: PathBuf) -> PathBuf {
    match path.to_string_lossy().strip_prefix(r"\\?\") {
        Some(rest) if !rest.starts_with("UNC") => PathBuf::from(rest),
        _ => path,
    }
}

// The window app has no console, so startup steps go to a file.
fn note(data: &Path, message: &str) {
    let _ = std::fs::create_dir_all(data);
    if let Ok(mut file) = std::fs::OpenOptions::new().create(true).append(true).open(data.join("shell.log")) {
        let _ = writeln!(file, "{message}");
    }
}

// Known without Tauri, so even a crash before the window exists is recorded.
fn log_dir() -> PathBuf {
    let base = std::env::var_os("APPDATA").or_else(|| std::env::var_os("HOME")).unwrap_or_default();
    PathBuf::from(base).join("iq.alrafidain.essentials")
}

fn free_port() -> std::io::Result<u16> {
    if let Some(p) = std::env::var("SNOWFX_PORT").ok().and_then(|v| v.parse().ok()) {
        return Ok(p); // used by the packaged-app test
    }
    Ok(TcpListener::bind("127.0.0.1:0")?.local_addr()?.port())
}

fn healthy(port: u16) -> bool {
    let Ok(mut s) = TcpStream::connect(("127.0.0.1", port)) else { return false };
    let _ = s.set_read_timeout(Some(Duration::from_secs(3)));
    let request = format!("GET /api/health HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n");
    let mut reply = [0u8; 32];
    s.write_all(request.as_bytes()).is_ok() && s.read(&mut reply).map(|n| reply[..n].windows(3).any(|w| w == b"200")).unwrap_or(false)
}

fn start_python(payload: PathBuf, data: PathBuf, port: u16) -> Result<Child, String> {
    let python = if cfg!(windows) { payload.join("python").join("python.exe") } else { payload.join("python").join("bin").join("python3") };
    if !python.is_file() {
        return Err(format!("The bundled Python runtime is missing: {}. Please reinstall.", python.display()));
    }
    std::fs::create_dir_all(&data).map_err(|e| e.to_string())?;
    let log = std::fs::File::create(data.join("backend.log")).map_err(|e| e.to_string())?;
    let mut cmd = Command::new(python);
    cmd.arg(payload.join("app").join("launcher.py"))
        .arg(port.to_string())
        .arg(data.join("data"))
        .env("PYTHONDONTWRITEBYTECODE", "1")
        .env("PYTHONUTF8", "1")
        .env("PYTHONUNBUFFERED", "1")
        .env("SNOWFX_PARENT_PID", std::process::id().to_string())
        .env_remove("PYTHONHOME")
        .env_remove("PYTHONPATH")
        .stdin(if cfg!(windows) { Stdio::null() } else { Stdio::piped() }) // see launcher.py
        .stdout(log.try_clone().map_err(|e| e.to_string())?)
        .stderr(log);
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        cmd.creation_flags(0x0800_0000); // no console window
    }
    cmd.spawn().map_err(|e| format!("Could not start the analysis service: {e}"))
}

fn main() {
    note(&log_dir(), "process started");
    std::panic::set_hook(Box::new(|info| note(&log_dir(), &format!("panic: {info}"))));
    let app = tauri::Builder::default()
        .manage(Backend(Mutex::new(None)))
        .setup(|app| {
            note(&log_dir(), "setup: creating the window");
            let downloads = app.path().download_dir().ok();
            let window = WebviewWindowBuilder::new(app, "main", WebviewUrl::App("index.html".into()))
                .title("Al-Rafidain Essentials")
                .inner_size(1280.0, 860.0)
                .on_download(move |_, event| {
                    if let DownloadEvent::Requested { destination, .. } = event {
                        if let (Some(dir), Some(name)) = (&downloads, destination.file_name().map(|n| n.to_owned())) {
                            *destination = dir.join(name);
                        }
                    }
                    true
                })
                .build()?;
            note(&log_dir(), "setup: window created");
            let payload = plain(app.path().resource_dir()?).join("payload");
            let data = app.path().app_data_dir()?;
            let handle = app.handle().clone();
            note(&data, &format!("starting; payload = {}", payload.display()));
            std::thread::spawn(move || {
                let result = free_port().map_err(|e| e.to_string()).and_then(|port| {
                    let child = start_python(payload, data.clone(), port)?;
                    *handle.state::<Backend>().0.lock().unwrap() = Some(child);
                    let start = Instant::now();
                    while start.elapsed() < Duration::from_secs(120) {
                        if healthy(port) {
                            eprintln!("backend ready after {} ms", start.elapsed().as_millis());
                            return Ok(port);
                        }
                        if let Some(c) = handle.state::<Backend>().0.lock().unwrap().as_mut() {
                            if let Ok(Some(status)) = c.try_wait() {
                                return Err(format!("The analysis service stopped ({status}). See {}", data.join("backend.log").display()));
                            }
                        }
                        std::thread::sleep(Duration::from_millis(200));
                    }
                    Err(format!("The analysis service did not answer. See {}", data.join("backend.log").display()))
                });
                match &result {
                    Ok(port) => note(&data, &format!("service ready on port {port}")),
                    Err(message) => note(&data, &format!("startup failed: {message}")),
                }
                match result {
                    Ok(port) => {
                        if let Ok(url) = Url::parse(&format!("http://127.0.0.1:{port}/")) {
                            let _ = window.navigate(url);
                        }
                    }
                    Err(message) => {
                        let text = format!("{message:?}"); // quoted and escaped for JavaScript
                        let _ = window.eval(&format!("document.getElementById('error').textContent={text}"));
                    }
                }
            });
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building the application");
    app.run(|handle, event| {
        if let RunEvent::Exit = event {
            if let Some(mut child) = handle.state::<Backend>().0.lock().unwrap().take() {
                let _ = child.kill();
                let _ = child.wait();
            }
        }
    });
}
