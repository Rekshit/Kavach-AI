<p align="center"><img src="docs/banner.svg" alt="Kavach AI" width="100%"></p>
 
<p align="center">
<img src="https://img.shields.io/badge/Python-3.10+-2563EB?logo=python&logoColor=white">
<img src="https://img.shields.io/badge/Gemini-AI-4F46E5?logo=googlegemini&logoColor=white">
<img src="https://img.shields.io/badge/Three.js-3D-0F172A?logo=threedotjs">
<img src="https://img.shields.io/badge/status-prototype-FB923C">
</p>
 
<h3 align="center"><a href="https://YOUR-USERNAME.github.io/YOUR-REPO/">🚀 Open the live demo</a></h3>
 
**Kavach AI** turns hours of Hindi and English YouTube news into short story cards, each linked to the videos it came from.
 
## ✨ What you get
 
| | |
|---|---|
| 🔥 **Top headlines** | The most widely covered stories first |
| 🔗 **Source links** | Jump straight to the YouTube videos |
| 📅 **Calendar filter** | Browse the news by date |
| 🗂️ **Topics and search** | Find a subject, place or channel |
| 🎙️ **60-second brief** | Top 5 stories read aloud with captions |
| 🇮🇳 **EN / हिं** | Switch the interface language |
 
## ⚙️ How it works
 
```mermaid
flowchart LR
  A[📺 YouTube Data API] --> B[📝 Transcripts] --> C[📦 Batches of 25] --> D[🤖 Gemini] --> E[🗂️ Daily events] --> F[🌐 Website]
```
 
## 🏁 Run it
 
```bash
pip install -r requirements.txt
cp .env.example .env        # add your API keys
python run.py               # full pipeline
python translate.py         # optional: Hindi for the newest 30 stories
```
Then open `web/index.html`.
 
## 📁 Structure
 
```
Src/Collectors    metadata and transcripts
Src/AiAnalyzer    Gemini batch analysis
Data/             raw and processed data
web/              the website
run.py            one-command pipeline
```
 
## 🛣️ Roadmap
 
- [ ] Claim verification against independent sources
- [ ] Merge duplicate stories
- [ ] Multiple categories per story
- [ ] More sources: Reddit, X
 
