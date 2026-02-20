# Gamification Engine System Design: Revora (RecoverAI)

## 1. Architecture Role
The Gamification Engine operates as an **independent, centralized logic layer (microservice/module)** rather than a standalone UI screen. It acts as an observer in an event-driven architecture. 

Instead of embedding point-calculation logic inside the Medication or Sleep modules, those independent systems simply emit lightweight events (e.g., `MEDICATION_LOGGED`). The Gamification Engine listens to the global event bus, ingests these events, independently evaluates them against current rules (e.g., "Is this the 5th day in a row?"), and asynchronously updates the user's gamification state (points, streaks, badges) without blocking the primary application flow.

---

## 2. Event-Based System
The architecture utilizes a **Publish-Subscribe (Pub/Sub)** model.

*   **Medication Logged:** The Medication Tracker publishes `{event: 'MED_TAKEN', user_id: 123, timestamp: '...', metadata: {med_id: 5}}`.
*   **Sleep Recorded:** The Sleep Tracker publishes `{event: 'SLEEP_LOGGED', hours: 7.5}`.
*   **Exercise Completed:** The Physio module publishes `{event: 'EXERCISE_DONE', duration_mins: 15}`.
*   **Symptoms Submitted:** The Daily Check-In publishes `{event: 'CHECKIN_COMPLETE', symptom_count: 2}`.

The Gamification Engine subscribes to all these topics. When an event arrives, it routes it to the correct internal processor (e.g., passing `EXERCISE_DONE` to both the Point Calculator and the Streak Manager).

---

## 3. Core Engines to Implement

### A. Streak Engine
Evaluates time-series consistency. It checks the time delta since the last event of the same type. If within the valid window (e.g., < 36 hours for a daily streak), the streak increments. If outside, it resets to 1. 

### B. Points Engine
A rule-based calculator mapping event types to point values. Contains multipliers (e.g., `Base Points x Streak Multiplier = Total Awarded`).

### C. Badge System
Listens for threshold events. (Example: "Total Workouts >= 10"). Driven by a rules table `badge_requirements`. When a threshold is met, it mints a badge record for the user.

### D. Level Progression
An algorithmic curve (e.g., $Level = \lfloor\sqrt{Total Points / 100}\rfloor$). Points Engine triggers a level re-calculation after every points addition to check for a level-up event.

### E. Reward Unlock System
Listens to the Level Progression and Badge Systems. When specific milestones are hit, it drops tangible rewards (e.g., "Premium AI Consultation Unlocked" or UI themes).

---

## 4. Data Flow

1.  **User Action:** User marks "Calcium 500mg" as taken on the Dashboard.
2.  **Event Emission:** Backend Medication API processes the action and fires an asynchronous `MEDICATION_TAKEN` event to the message broker (e.g., Redis PubSub, RabbitMQ, or an internal event emitter).
3.  **Gamification Engine Ingestion:** The engine pulls the event from the broker.
4.  **Reward Calculation:** 
    *   *Points Engine* awards +10 base points.
    *   *Streak Engine* verifies this is the 3rd consecutive day and adds a +5 point streak bonus.
5.  **Database Update:** The engine commits the new point total (1200 → 1215) and streak count to the database.
6.  **UI Refresh:** The engine fires a WebSocket/Server-Sent Event (SSE) back to the client: `{type: 'GAMIFICATION_UPDATE', points_added: 15, current_streak: 3}`. The UI intercepts this and triggers a floating "+15 Points" animation toast on the dashboard.

---

## 5. UI Integration (The Distributed Approach)
Gamification is not isolated; it is woven into the fabric of the app:

*   **Dashboard Stats:** A persistent top-bar widget showing Current Level, XP progress bar, and Total Points.
*   **Sleep / Exercise Tracker:** "Current Streak: 🔥 5 Days" dynamically rendered at the top of their respective tracking cards.
*   **AI Companion/Check-in:** When submitting a check-in, the success modal includes a localized gamification tag: `"⭐ +20 XP for checking in today!"`
*   **Profile Achievements:** A dedicated tab within the user profile illustrating a grid of greyscaled/colored badges and unlockable rewards.

---

## 6. Database Design (Relational Schema)

**`user_gamification` (Core State)**
*   `user_id` (PK, FK)
*   `total_points` (INT)
*   `current_level` (INT)
*   `updated_at` (TIMESTAMP)

**`user_streaks`**
*   `user_id` (FK)
*   `activity_type` (VARCHAR - e.g., 'medication', 'checkin', 'exercise')
*   `current_streak` (INT)
*   `longest_streak` (INT)
*   `last_event_date` (DATE)
*   *Composite PK: (user_id, activity_type)*

**`badges` (System Catalog)**
*   `badge_id` (PK)
*   `name` (VARCHAR)
*   `description` (TEXT)
*   `icon_url` (VARCHAR)

**`user_badges`**
*   `user_id` (FK)
*   `badge_id` (FK)
*   `awarded_at` (TIMESTAMP)

**`gamification_ledgers` (Audit/History)**
*   `id` (PK)
*   `user_id` (FK)
*   `event_type` (VARCHAR)
*   `points_delta` (INT)
*   `reason` (VARCHAR)
*   `created_at` (TIMESTAMP)

---

## 7. API Endpoints

While the engine is mostly event-driven internally, it exposes REST endpoints for the frontend to query state:

*   `GET /api/gamification/status`
    *   *Returns:* `{ points: 1215, level: 4, next_level_xp: 1500 }`
*   `GET /api/gamification/streaks`
    *   *Returns:* `[{ type: 'medication', current: 3 }, { type: 'exercise', current: 0 }]`
*   `GET /api/gamification/badges`
    *   *Returns list of earned vs. locked badges.*
*   `GET /api/gamification/history?limit=10`
    *   *Returns ledger logs for the "Recent Activity" UI.*
*   *(Internal/Private)* `POST /internal/gamification/event`
    *   *Fallback webhook for microservices to push events if an event bus isn't deployed.*

---

## 8. Scalability + Real World Design

### Anti-Cheat Validation
*   **Rate Limiting:** Engine ignores `EXERCISE_DONE` events if fired more than 3 times a day to prevent users spamming buttons for arbitrary points.
*   **Cooldowns:** Requires a minimum time delta between specific actions (e.g., cannot log 12 hours of sleep twice within 10 hours).

### Event Queue Handling
*   Using an asynchronous message broker (like RabbitMQ, Kafka, or AWS SQS) ensures that if the Gamification Engine server crashes, events queue up and are processed when the server restarts, never losing user points.

### Offline Sync
*   Mobile or PWA frontends cache events locally (using IndexedDB/localStorage) if the network drops. Upon reconnection, an array of timestamped `{ type: 'EVENT', time: '...'}` objects is synced to the backend to retroactively award points and maintain valid streaks.

### Rules Engine / Personalization
*   Gamification weights are decoupled from code into a config file or database (`gamification_rules` table). This allows administrators to run "Double XP Weekends" or tailor points based on patient risk categories (e.g., High-Risk patients get 3x points for completing guided breathing exercises to strongly incentivize stress reduction).
