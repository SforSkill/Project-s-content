//! `ps-content check [dir]` validates the content against its manifest;
//! `ps-content manifest [dir]` rewrites the manifest after a content change.

use std::path::PathBuf;
use std::process::ExitCode;

fn main() -> ExitCode {
    let mut args = std::env::args().skip(1);
    let cmd = args.next().unwrap_or_default();
    let root = args
        .next()
        .map(PathBuf::from)
        .unwrap_or_else(|| PathBuf::from("."));
    let version = std::fs::read_to_string(root.join("version.txt")).unwrap_or_default();
    let actual = match ps_content_check::build(&root, version.trim()) {
        Ok(m) => m,
        Err(e) => {
            eprintln!("invalid content: {e}");
            return ExitCode::FAILURE;
        }
    };
    if cmd == "check" {
        if let Err(e) = ps_content_check::check_catalog(&root) {
            eprintln!("asset catalog: {e}");
            return ExitCode::FAILURE;
        }
    }
    match cmd.as_str() {
        "manifest" => {
            let path = root.join(ps_content_check::MANIFEST_PATH);
            if let Err(e) = std::fs::write(&path, ps_content_check::to_toml(&actual)) {
                eprintln!("{}: {e}", path.display());
                return ExitCode::FAILURE;
            }
            println!(
                "{}: {} files, fingerprint {}",
                path.display(),
                actual.files.len(),
                actual.data_fingerprint
            );
            ExitCode::SUCCESS
        }
        "check" => match ps_content_check::read(&root) {
            Ok(expected) => {
                let diff = ps_content_check::diff(&expected, &actual);
                for d in &diff {
                    eprintln!("{d}");
                }
                if diff.is_empty() {
                    println!(
                        "content {} valid: {} files, fingerprint {}",
                        actual.version,
                        actual.files.len(),
                        actual.data_fingerprint
                    );
                    ExitCode::SUCCESS
                } else {
                    eprintln!(
                        "manifest out of date: run `cargo run -p ps-content-check -- manifest`"
                    );
                    ExitCode::FAILURE
                }
            }
            Err(e) => {
                eprintln!("{e}");
                ExitCode::FAILURE
            }
        },
        _ => {
            eprintln!("usage: ps-content <check|manifest> [content dir]");
            ExitCode::from(2)
        }
    }
}
