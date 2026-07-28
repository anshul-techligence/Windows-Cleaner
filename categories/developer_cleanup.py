"""
Developer Mode cleanup: Python, Node, Rust, Go, Java, AI/ML caches, etc.
Only cleans regenerable caches — never source code or project files.
"""
from pathlib import Path
from core.scanner import register, ScanItem
from core.utils import expand_env, iter_files

HOME = Path.home()
LOCAL = expand_env("%LOCALAPPDATA%")
APPDATA = expand_env("%APPDATA%")


def _collect(dirs, desc, patterns=None):
    items = []
    for d in dirs:
        for f in iter_files(d, patterns):
            if f.is_file():
                items.append(ScanItem(f, description=desc))
    return items


@register("dev_pip_cache", "pip Cache")
def scan_pip():
    return _collect([LOCAL / "pip/Cache"], "pip download cache")


@register("dev_conda_pkgs", "Conda Package Cache")
def scan_conda():
    dirs = [HOME / "anaconda3/pkgs", HOME / "miniconda3/pkgs", HOME / ".conda/pkgs"]
    return _collect(dirs, "Conda package cache")


@register("dev_poetry_cache", "Poetry Cache")
def scan_poetry():
    return _collect([APPDATA / "pypoetry/Cache"], "Poetry cache")


@register("dev_uv_cache", "uv Cache")
def scan_uv():
    return _collect([LOCAL / "uv/cache"], "uv cache")


@register("dev_npm_cache", "npm Cache")
def scan_npm():
    return _collect([APPDATA / "npm-cache"], "npm cache")


@register("dev_yarn_cache", "Yarn Cache")
def scan_yarn():
    return _collect([LOCAL / "Yarn/Cache"], "Yarn cache")


@register("dev_pnpm_cache", "pnpm Cache")
def scan_pnpm():
    return _collect([LOCAL / "pnpm/store"], "pnpm store cache")


@register("dev_bun_cache", "Bun Cache")
def scan_bun():
    return _collect([HOME / ".bun/install/cache"], "Bun install cache")


@register("dev_cargo_cache", "Cargo Registry Cache")
def scan_cargo():
    dirs = [HOME / ".cargo/registry/cache", HOME / ".cargo/registry/src"]
    return _collect(dirs, "Cargo registry cache")


@register("dev_go_cache", "Go Module Cache")
def scan_go():
    return _collect([HOME / "go/pkg/mod/cache"], "Go module cache")


@register("dev_gradle_cache", "Gradle Cache")
def scan_gradle():
    return _collect([HOME / ".gradle/caches"], "Gradle cache")


@register("dev_maven_cache", "Maven Local Repository Cache")
def scan_maven():
    # Only .lastUpdated files are safe to delete
    items = []
    for f in iter_files(HOME / ".m2/repository", ["*.lastUpdated", "*.lastUpdated.properties"]):
        items.append(ScanItem(f, description="Maven stale update marker"))
    return items


@register("dev_huggingface", "Hugging Face Model Cache")
def scan_huggingface():
    dirs = [HOME / ".cache/huggingface/hub", HOME / ".cache/huggingface/datasets"]
    items = []
    for d in dirs:
        for f in iter_files(d, ["*.lock", "tmp*"]):
            items.append(ScanItem(f, description="Hugging Face temp/lock file"))
    return items


@register("dev_torch_cache", "PyTorch Hub Cache")
def scan_torch():
    return _collect([HOME / ".cache/torch/hub"], "PyTorch hub cache")


@register("dev_ollama_blobs", "Ollama Blob Cache")
def scan_ollama():
    return _collect([HOME / ".ollama/models/blobs"], "Ollama model blob (incomplete)")


@register("dev_docker_build", "Docker Build Cache")
def scan_docker_build():
    dirs = [LOCAL / "Docker/wsl/data"]
    items = []
    for d in dirs:
        for f in iter_files(d, ["*.tmp"]):
            items.append(ScanItem(f, description="Docker build temp"))
    return items


@register("dev_flutter_cache", "Flutter/Dart Cache")
def scan_flutter():
    dirs = [HOME / ".pub-cache/hosted", HOME / ".dart_tool"]
    return _collect(dirs, "Flutter/Dart pub cache")


@register("dev_unity_cache", "Unity Editor Cache")
def scan_unity():
    dirs = [LOCAL / "Unity/cache", APPDATA / "Unity/Asset Store-5.x"]
    return _collect(dirs, "Unity cache")


@register("dev_android_cache", "Android SDK/Gradle Cache")
def scan_android():
    dirs = [HOME / ".android/cache", HOME / ".gradle/caches/modules-2/files-2.1"]
    return _collect(dirs, "Android/Gradle cache")


@register("dev_cuda_cache", "CUDA Compilation Cache")
def scan_cuda():
    return _collect([HOME / ".nv/ComputeCache"], "CUDA compute cache")
