# Implementation TODO List

## ✅ Completed (MVP Phase 0-1)

- [x] Project structure
- [x] Core database (SQLite with WAL)
- [x] State machine
- [x] Retry and backoff utilities
- [x] Budget monitoring
- [x] Telegram notifier
- [x] Logging with secret masking
- [x] Topic Agent (basic)
- [x] Script Agent (basic)
- [x] Orchestrator skeleton
- [x] Watchdog
- [x] Configuration files
- [x] Setup documentation

## 🚧 In Progress / TODO

### Phase 2: Complete Core Agents

#### Character Agent
- [ ] Character sheet database
- [ ] Reference image generation
- [ ] Consistency checking across scenes
- [ ] Style prompt integration

#### Voice Agent
- [ ] Gemini TTS integration
- [ ] Per-scene audio generation
- [ ] Audio quality validation
  - [ ] Silence detection
  - [ ] Clipping detection
  - [ ] Duration verification
- [ ] Fallback TTS (Google TTS or local)

#### Video Agent
- [ ] FFmpeg video assembly
  - [ ] Image + audio → scene clip
  - [ ] Ken Burns effect (zoom/pan)
  - [ ] Scene concatenation
- [ ] Subtitle generation
  - [ ] Word timing estimation
  - [ ] Burn-in with FFmpeg
- [ ] Background music
  - [ ] Music library setup
  - [ ] Audio ducking
  - [ ] LUFS normalization
- [ ] Thumbnail generation
- [ ] Format validation (codec, aspect ratio, etc.)

#### Quality Agent
- [ ] Duration validation
- [ ] Format/codec checks (ffprobe)
- [ ] Audio quality analysis
  - [ ] Silence percentage
  - [ ] LUFS levels
  - [ ] Clipping detection
- [ ] Text safety checks
  - [ ] Banned word scanning
  - [ ] Content moderation
- [ ] Image quality checks
  - [ ] Key frame extraction
  - [ ] Gemini vision analysis
  - [ ] Artifact detection
- [ ] Metadata validation
- [ ] Scoring system (0-100)
- [ ] Fix vs reject logic

#### YouTube Agent
- [ ] OAuth credential management
- [ ] Resumable upload
- [ ] Video metadata setting
  - [ ] Title, description, tags
  - [ ] Category, language
  - [ ] `selfDeclaredMadeForKids`
  - [ ] `containsSyntheticMedia`
- [ ] Thumbnail upload
- [ ] Scheduling (`publishAt`)
- [ ] Upload verification
- [ ] Error handling and retry

#### Analytics Agent
- [ ] YouTube Analytics API integration
- [ ] Daily metrics collection
  - [ ] Views
  - [ ] Watch time
  - [ ] Retention
  - [ ] CTR
  - [ ] Subscriber changes
- [ ] Weekly aggregation
- [ ] Topic scoring
- [ ] Performance reports
- [ ] Anomaly detection
- [ ] Auto-pause on warnings

### Phase 3: Integration & Testing

- [ ] End-to-end pipeline test
- [ ] Fault injection tests
  - [ ] API failures
  - [ ] Network interruptions
  - [ ] Disk full
  - [ ] Process crashes
- [ ] Recovery testing
- [ ] Cost monitoring validation
- [ ] Buffer management testing

### Phase 4: Content & Assets

- [ ] Font files for subtitles
- [ ] Music library
  - [ ] Find royalty-free music
  - [ ] License documentation
  - [ ] Music database entries
- [ ] Default character designs
- [ ] Style guide refinement

### Phase 5: Optimization

- [ ] Caching strategy
  - [ ] Scene-level caching
  - [ ] Character reference caching
- [ ] Performance profiling
- [ ] Memory usage optimization
- [ ] Parallel processing where possible
- [ ] Disk cleanup automation

### Phase 6: Advanced Features

- [ ] A/B testing for topics
- [ ] Thumbnail A/B testing
- [ ] Title optimization
- [ ] Trend detection
- [ ] Seasonal content planning
- [ ] Series/storyline continuity
- [ ] Multi-language support

### Phase 7: Polish

- [ ] Comprehensive error messages
- [ ] Better Telegram reports (formatting, charts)
- [ ] Web dashboard (optional)
- [ ] Backup automation
- [ ] Database migration system
- [ ] Configuration hot-reload
- [ ] Graceful shutdown handling

## Known Issues / Limitations

1. **Gemini API pricing** - Prices change, need regular updates
2. **Character consistency** - Image generation may vary, need strong reference
3. **YouTube audit** - May take weeks, videos restricted until approved
4. **Made for Kids** - Limited features and monetization
5. **Quota management** - Gemini free tier limits may be tight
6. **Voice naturalness** - TTS may sound robotic
7. **No A/B testing** - Initial version uses single upload
8. **Limited analytics** - Some metrics require channel size thresholds

## Future Considerations

- [ ] Multi-channel support
- [ ] Template system for different content types
- [ ] Community post automation
- [ ] Cross-platform (TikTok, Instagram Reels)
- [ ] Advanced ML for quality prediction
- [ ] Real-time trend adaptation
- [ ] Interactive elements (polls, end screens)
- [ ] Merchandise tie-ins

## Questions to Answer

1. Best music sources? (YouTube Audio Library, Incompetech, etc.)
2. Optimal video length for retention?
3. Best posting times for target audience?
4. Thumbnail vs video title - which matters more?
5. How much variety vs consistency in style?
6. When to introduce recurring characters vs one-offs?

---

**Priority Order:**
1. Video Agent (critical path blocker)
2. Quality Agent (safety gate)
3. YouTube Agent (delivery mechanism)
4. Voice Agent (content completion)
5. Character Agent (quality improvement)
6. Analytics Agent (learning loop)

**Estimated Timeline:**
- Week 1-2: Video, Quality, Voice Agents
- Week 3: YouTube Agent + testing
- Week 4: Character Agent + integration
- Week 5: Analytics + refinement
- Week 6+: Testing, monitoring, optimization
