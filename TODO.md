# SHiFTyIPTV Project TODO

## Phase 1: Exploration & Research
- [x] Inspect the repository (Done)
- [x] Research HLS and IPTV streaming architecture
- [x] Investigate Pluto TV's HSL behavior (Ads, transitions, etc.)

## Phase 2: Design & Architecture
- [ ] Define application architecture (Backend, Streaming Engine, Dashboard, Database)
- [ ] Design Database schema (Providers, Channels, EPG, Settings, Logs)
- [ ] Design API specification (REST/WebSockets)
- [ ] Design Streaming Engine logic (HLS management, Segment monitoring, Recovery)
- [ ] Design Dashboard UI/UX (Dark theme, Dashboard, Providers, Channels, Monitoring, EPG, Settings)

## Phase 3: Backend Implementation
- [x] Setup project structure and base environment
- [x] Implement Database layer
- [x] Implement Provider management (M3U import, testing, etc.)
- [x] Implement Channel management (Metadata, groups, etc.)
- [x] Implement API endpoints
- [ ] Implement EPG management (XMLTV import, matching, etc.)

## Phase 4: HLS Streaming Engine (Core)
- [x] Implement HLS playlist parsing (Master, Media, Live)
- [x] Implement Segment monitoring and management
- [x] Implement Stream recovery logic (Retry, backoch, reconnection)
- [x] Implement Stream handoff mechanism (Handling playlist/segment changes)
- [x] Implement Stream delivery (HTTP/HLS/MPEG-TS passthrough)
- [x] Implement optional FFmpeg remuxing/transcoding capability

## Phase 5: Web Dashboard Implementation
- [ ] Setup Web Dashboard (React/Vue/Svelte/etc.)
- [ ] Implement Dashboard Overview (Stats)
- [ ] Implement Provider Management UI
- [ ] Implement Channel Management UI
- [ ] Implement Stream Monitoring UI (Active connections, logs, etc.)
- [ ] Implement EPG Management UI
- [ ] Implement Settings UI

## Phase 6: Monitoring, Logging, & Testing
- [ ] Implement detailed logging system (Per-stream diagnostic history)
- [ ] Implement monitoring and alerting
- [ ] Implement automated test suite (M3U, EPG, HLS parsing, Recovery, API, etc.)
- [ ] Implement Mock HLS providers for testing

## Phase 7: Deployment & Finalization
- [ ] Implement Dockerfile and Docker Compose
- [ ] Implement Authentication and Security
- [ ] Complete Documentation (README, Technical Docs)
- [ ] Final Testing and Debugging
- [ ] Prepare GitHub Release
