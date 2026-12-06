<div align="center">
  <a href="https://tahaenasraoui-debug.github.io/taha/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg" />
      <img alt="Mohamed Taha Enasraoui - Language models, world models, and the engines that run them" src="assets/hero-light.svg" width="100%" />
    </picture>
  </a>
</div>

<p align="center">
  <a href="https://tahaenasraoui-debug.github.io/taha/">
    <img src="https://img.shields.io/badge/Portfolio-taha-2753E8?style=flat-square&logo=githubpages&logoColor=white" alt="Portfolio" />
  </a>
  <a href="https://huggingface.co/Tahary">
    <img src="https://img.shields.io/badge/Hugging_Face-Tahary-1F242D?style=flat-square&logo=huggingface&logoColor=white" alt="Hugging Face" />
  </a>
  <a href="https://www.linkedin.com/in/mohamed-taha-enasraoui-665a92231/">
    <img src="https://img.shields.io/badge/LinkedIn-Mohamed_Taha_Enasraoui-1F242D?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn" />
  </a>
  <a href="mailto:tahaenasraoui@gmail.com">
    <img src="https://img.shields.io/badge/Email-tahaenasraoui%40gmail.com-1F242D?style=flat-square&logo=gmail&logoColor=white" alt="Email" />
  </a>
</p>

<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/telemetry-dark.svg" />
    <source media="(prefers-color-scheme: light)" srcset="assets/telemetry-light.svg" />
    <img alt="Engineering specifications and live GitHub telemetry" src="assets/telemetry-light.svg" width="100%" />
  </picture>
</div>

---

### Flagship Systems

<table>
  <tr>
    <td width="50%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/Hybrid-0.1-85M">Hybrid-0.1-85M</a></b>
      &nbsp;·&nbsp;<a href="https://github.com/tahaenasraoui-debug/Hybrid-0.1-85M">GitHub</a>
      &nbsp;·&nbsp;<a href="https://huggingface.co/Tahary/Hybrid-0.1-85M">Hugging Face</a><br>
      <sub>85.03M RoPE/SwiGLU/GQA causal transformer trained from scratch in PyTorch for lossless speculative decoding with 4-bit NF4 Qwen targets under 2.8 GB VRAM, paired with a standalone C++ AVX2/OpenMP engine featuring O(1) pointer-rewind KV-cache rollback (<code>418.0x</code> faster, <code>1.000000</code> cosine match).</sub><br><br>
      <code>PyTorch</code> <code>C++</code> <code>AVX2</code> <code>OpenMP</code>
    </td>
    <td width="50%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/mundus-0.1-85-230M">mundus-0.1-85-230M</a></b>
      &nbsp;·&nbsp;<a href="https://github.com/tahaenasraoui-debug/mundus-0.1-85-230M">GitHub</a>
      &nbsp;·&nbsp;<a href="https://huggingface.co/Tahary/mundus-0.1-world-model">Hugging Face</a><br>
      <sub>Two-stage VQ-VAE and causal transformer world model (<code>88.2M</code> / <code>232.1M</code> / <code>3.18B</code> presets) simulating interactive physics and four self-contained NumPy games (including a DDA 3D raycaster) purely in latent imagination with zero underlying game engine.</sub><br><br>
      <code>Python</code> <code>PyTorch</code> <code>VQ-VAE</code> <code>NumPy</code>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/micro-rag">micro-rag</a></b>
      &nbsp;·&nbsp;<a href="https://github.com/tahaenasraoui-debug/micro-rag">GitHub</a><br>
      <sub>Pure safe Rust (<code>#![forbid(unsafe_code)]</code>) layered semantic caching engine: L1 exact lookup (<code>0.53 us/q</code>), L2 per-scope contiguous Flat + auto-promoted HNSW (<code>5,914 QPS</code> at <code>100.0%</code> Recall@10), and L3 <code>HeuristicSafetyGuard</code> backed by crash-safe Binary WAL v2 (<code>MRAGWAL2</code>) with CRC32 torn-tail recovery.</sub><br><br>
      <code>Rust</code> <code>HNSW</code> <code>Binary WAL</code> <code>Semantic Cache</code>
    </td>
    <td width="50%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/tensile">tensile</a></b>
      &nbsp;·&nbsp;<a href="https://github.com/tahaenasraoui-debug/tensile">GitHub</a>
      &nbsp;·&nbsp;<a href="https://tahaenasraoui-debug.github.io/tensile/">Live Sandbox</a><br>
      <sub>Reverse-mode automatic differentiation engine and deep learning framework written from scratch in pure NumPy (dynamic DAGs, <code>Conv2d</code>, <code>LayerNorm</code>, <code>AdamW</code>, LR schedulers) with zero ML dependencies underneath, paired with an in-browser neural workbench.</sub><br><br>
      <code>Python</code> <code>NumPy</code> <code>Autograd</code> <code>Canvas</code>
    </td>
  </tr>
</table>

### Measured Benchmarks

| System | Workload / Benchmark | Baseline | Engineered Engine | Result |
| :--- | :--- | ---: | ---: | :--- |
| [`Hybrid-0.1-85M`](https://github.com/tahaenasraoui-debug/Hybrid-0.1-85M) | KV-cache rollback on CPU | `88.93 us` (PyTorch) | `0.21 us` (C++ O(1) rewind) | **`418.0x` faster** |
| [`Hybrid-0.1-85M`](https://github.com/tahaenasraoui-debug/Hybrid-0.1-85M) | Model load & CPU parity | `~1,200 ms` (PyTorch) | `68.87 ms` (C++ engine) | **`17.4x` load, `1.000000` cosine** |
| [`micro-rag`](https://github.com/tahaenasraoui-debug/micro-rag) | 10,000 x 384d clustered HNSW | `771 QPS` / `1,256.0 us` p50 (Flat) | `5,914 QPS` / `165.0 us` p50 | **`7.7x` QPS at `100.0%` Recall@10** |
| [`micro-rag`](https://github.com/tahaenasraoui-debug/micro-rag) | L1 normalized semantic cache hit | Full embedding + search | Normalized O(1) cache hit | **`0.53 us/q` average** |

<sub>All metrics come directly from each repository's reproducible benchmark scripts on CPU (`Hybrid-0.1-85M` PyTorch eager comparison; `micro-rag` Linux x86_64 release benchmark).</sub>

---

### Selected Systems, Vision & Tools

<table>
  <tr>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/kinetictype-cv">kinetictype-cv</a></b><br>
      <sub>60 FPS webcam touch-typing coach fusing MediaPipe 21-landmark hand tracking with keystroke biomechanics and adaptive per-key weakness drills.</sub><br><br>
      <a href="https://tahaenasraoui-debug.github.io/kinetictype-cv/">Live Demo</a> &nbsp;|&nbsp; <code>TypeScript</code> <code>MediaPipe</code>
    </td>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/kgb">kgb</a></b><br>
      <sub>Client-side GBA/GBC/NDS ROM utility, DS Banner Studio, and mGBA WASM player for 3DS Virtual Console CIA files with Python CLI parity.</sub><br><br>
      <a href="https://kgb-theta.vercel.app">Live Demo</a> &nbsp;|&nbsp; <code>TypeScript</code> <code>WASM</code>
    </td>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/vault-ledger">vault-ledger</a></b><br>
      <sub>Air-gapped <code>#![forbid(unsafe_code)]</code> Rust + Tauri v2 desktop invoice ledger with embedded Gemma 2B GGUF and SHA-256 chained SQLite WAL.</sub><br><br>
      <code>Rust</code> <code>Tauri v2</code> <code>SQLite</code>
    </td>
  </tr>
  <tr>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/Verdant-Knight">Verdant-Knight</a></b><br>
      <sub>Offline-first naturalist RPG powered by on-device open-weight AI over WebGPU. Photograph wildlife offline to progress your character sheet.</sub><br><br>
      <a href="https://tahaenasraoui-debug.github.io/Verdant-Knight/">Live Demo</a> &nbsp;|&nbsp; <code>WebGPU</code> <code>JavaScript</code>
    </td>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/rusty-synth">rusty-synth</a></b><br>
      <sub>8-voice lock-free, zero-allocation, zero-syscall pure Rust terminal synthesizer paired with a real-time 2,048-point FFT ASCII audio visualizer.</sub><br><br>
      <code>Rust</code> <code>Audio DSP</code> <code>FFT</code>
    </td>
    <td width="33.3%" valign="top">
      <b><a href="https://github.com/tahaenasraoui-debug/c-reef">c-reef</a></b><br>
      <sub>Zero-dependency 30 FPS terminal ASCII aquarium in pure C99 featuring a double-buffered ANSI renderer, 12 marine species, and procedural acoustics.</sub><br><br>
      <code>C99</code> <code>POSIX</code> <code>ANSI</code>
    </td>
  </tr>
</table>

### Technical Toolkit

| Domain | Stack |
| :--- | :--- |
| **Languages** | `C++`, `C (C99)`, `Rust`, `Python`, `TypeScript`, `Bash`, `SQL` |
| **ML & Inference** | `PyTorch`, `NumPy`, `AVX2 / OpenMP`, `Candle`, `llama.cpp / Ollama`, `WebGPU`, `MediaPipe` |
| **Systems & Runtime** | `Arch Linux`, `Neovim`, `Tauri v2`, `SQLite WAL`, `CMake`, `Git / GitHub Actions` |
| **Focus Areas** | `Speculative Decoding & KV-Cache`, `World Models (VQ-VAE)`, `Semantic Caching & HNSW`, `Reverse-Mode Autodiff` |

<details>
<summary><b>More repositories &amp; live recent shipments</b></summary>

<br>

| Repository | Stack | Scope |
| :--- | :--- | :--- |
| [`paper-scalpel`](https://github.com/tahaenasraoui-debug/paper-scalpel) | `Python` `Ollama` | Layout-aware two-column academic PDF & LaTeX table parser for citation-grounded local LLM teardown |
| [`pyrowatch-core`](https://github.com/tahaenasraoui-debug/pyrowatch-core) | `TypeScript` `GIS` | Wildfire telemetry tracker, Rothermel fire-spread engine, and 2D Gaussian smoke dispersion simulator |
| [`sloth-tidy`](https://github.com/tahaenasraoui-debug/sloth-tidy) | `Python` `Pydantic v2` | Local file organizer daemon with schema-constrained local LLM routing and rollback logs |
| [`noted`](https://github.com/tahaenasraoui-debug/noted) | `Python` `CLI` | Tiered conversation memory skill (`Index -> Summary -> Transcript`) for agentic workflows |
| [`ghost-shell`](https://github.com/tahaenasraoui-debug/ghost-shell) | `TypeScript` `Canvas` | Zero-dependency CRT browser terminal emulator with procedural Web Audio synthesis and shaders |
| [`gladiator-stream`](https://github.com/tahaenasraoui-debug/gladiator-stream) | `JavaScript` `WebSocket` | 30 Hz WebSocket + 60 FPS HTML5 Canvas Twitch chat interactive boss-raid overlay for OBS |
| [`gh-profile`](https://github.com/tahaenasraoui-debug/gh-profile) | `Python` `TUI` | Multi-pane terminal UI for inspecting GitHub user profiles |
| [`Open-source-book-downloader`](https://github.com/tahaenasraoui-debug/Open-source-book-downloader) | `Python` `GUI` | Desktop app searching Project Gutenberg, Open Library, and Google Books public-domain texts |

#### Recent Public Pushes

<!-- RECENT_ACTIVITY_START -->

| Repository | Language | Updated | Summary |
| :--- | :--- | :--- | :--- |
| [`micro-rag`](https://github.com/tahaenasraoui-debug/micro-rag) | `TypeScript` | `2026-12-06` | micro-rag is a zero-dependency in-memory vector database and semantic caching engine. |
| [`kgb`](https://github.com/tahaenasraoui-debug/kgb) | `TypeScript` | `2026-12-06` | Extract GBA ROMs from 3DS Virtual Console CIA files directly in your browser. Also features G... |
| [`Verdant-Knight`](https://github.com/tahaenasraoui-debug/Verdant-Knight) | `JavaScript` | `2026-12-02` | An offline-first naturalist RPG powered by on-device open-weight AI (WebGPU). Step outside, p... |
| [`kinetictype-cv`](https://github.com/tahaenasraoui-debug/kinetictype-cv) | `TypeScript` | `2026-12-01` | Real-time computer vision touch-typing coach fusing 60 FPS MediaPipe hand tracking with keyst... |
| [`gladiator-stream`](https://github.com/tahaenasraoui-debug/gladiator-stream) | `JavaScript` | `2026-12-01` | Zero-latency Twitch chat interactive boss-raid overlay for OBS. |

<sub>Last synced 2026-12-06 UTC via GitHub GraphQL.</sub>

<!-- RECENT_ACTIVITY_END -->

</details>

---

<sub>Hacktoberfest 2026 Completionist &nbsp;|&nbsp; Codex x TwitchCon, MLH Global Hack Week, NASA Space Apps Casablanca. Looking for Summer 2027 internships or research collaborations where ML meets low-level systems: <a href="mailto:tahaenasraoui@gmail.com">tahaenasraoui@gmail.com</a>.</sub>
