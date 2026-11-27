//! Integrity manifest of Project-s-content: every shipped file with its size,
//! SHA-256 and the components that need it. The client and the server compare
//! it with what they load; releases embed it.

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use std::collections::BTreeMap;
use std::path::Path;

pub const MANIFEST_PATH: &str = "manifests/content.toml";
pub const FORMAT: u32 = 1;
/// Directories that make up the content, relative to the repository root.
pub const CONTENT_DIRS: [&str; 2] = ["configs", "maps"];

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Target {
    Client,
    Server,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct FileEntry {
    pub size: u64,
    pub sha256: String,
    pub targets: Vec<Target>,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct Manifest {
    pub format: u32,
    pub version: String,
    /// `GameData::fingerprint()`: client and server must report the same value.
    pub data_fingerprint: String,
    pub files: BTreeMap<String, FileEntry>,
}

/// Components that load a file. Everything shipped today is gameplay data
/// (collisions, rules, weapons) read by both; cosmetic-only assets will be
/// tagged `client` so servers skip them.
fn targets_for(_path: &str) -> Vec<Target> {
    vec![Target::Client, Target::Server]
}

pub fn build(root: &Path, version: &str) -> Result<Manifest, String> {
    let data = ps_sim::GameData::load(root)?;
    let mut files = BTreeMap::new();
    for dir in CONTENT_DIRS {
        let mut entries: Vec<_> = std::fs::read_dir(root.join(dir))
            .map_err(|e| format!("{dir}: {e}"))?
            .filter_map(Result::ok)
            .map(|e| e.path())
            .filter(|p| p.is_file())
            .collect();
        entries.sort();
        for path in entries {
            let name = path
                .file_name()
                .and_then(|n| n.to_str())
                .ok_or("non UTF-8 file name")?;
            if name.starts_with("local") {
                continue;
            }
            let bytes = std::fs::read(&path).map_err(|e| format!("{}: {e}", path.display()))?;
            let rel = format!("{dir}/{name}");
            let bytes = normalize(&bytes);
            files.insert(
                rel.clone(),
                FileEntry {
                    size: bytes.len() as u64,
                    sha256: hex(&Sha256::digest(&bytes)),
                    targets: targets_for(&rel),
                },
            );
        }
    }
    Ok(Manifest {
        format: FORMAT,
        version: version.to_string(),
        data_fingerprint: format!("{:016x}", data.fingerprint()),
        files,
    })
}

/// Hashes are computed on LF line endings so a Windows checkout gives the same manifest.
fn normalize(bytes: &[u8]) -> Vec<u8> {
    let mut out = Vec::with_capacity(bytes.len());
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'\r' && bytes.get(i + 1) == Some(&b'\n') {
            i += 1;
            continue;
        }
        out.push(bytes[i]);
        i += 1;
    }
    out
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

pub fn read(root: &Path) -> Result<Manifest, String> {
    let text = std::fs::read_to_string(root.join(MANIFEST_PATH))
        .map_err(|e| format!("{MANIFEST_PATH}: {e}"))?;
    toml::from_str(&text).map_err(|e| format!("{MANIFEST_PATH}: {e}"))
}

pub fn to_toml(m: &Manifest) -> String {
    toml::to_string_pretty(m).expect("manifest is plain data")
}

/// Differences between the manifest on disk and the content, empty when up to date.
pub fn diff(expected: &Manifest, actual: &Manifest) -> Vec<String> {
    let mut out = Vec::new();
    if expected.format != actual.format {
        out.push(format!("format {} != {}", expected.format, actual.format));
    }
    if expected.data_fingerprint != actual.data_fingerprint {
        out.push(format!(
            "data_fingerprint {} != {}",
            expected.data_fingerprint, actual.data_fingerprint
        ));
    }
    for (path, e) in &expected.files {
        match actual.files.get(path) {
            None => out.push(format!("{path}: missing")),
            Some(a) if a != e => out.push(format!("{path}: changed")),
            Some(_) => {}
        }
    }
    for path in actual
        .files
        .keys()
        .filter(|p| !expected.files.contains_key(*p))
    {
        out.push(format!("{path}: not in manifest"));
    }
    out
}
