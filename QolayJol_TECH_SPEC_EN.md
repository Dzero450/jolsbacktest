# QolayJol

## Technical Specification for the Hackathon MVP

**Version:** 2.0  
**Date:** March 19, 2026  
**Track:** Inclusive City  
**Format:** Expo mobile application + FastAPI server-side component  
**Status:** final working specification for the team

---

## 1. Basis of this document

This document is based on:

- the official file `/Users/kiroshi/Downloads/Темы_хакатона.pdf`
- the official file `/Users/kiroshi/Downloads/NIS Hackathon_шаблон для участников.pptx`
- the official documentation for Expo, FastAPI, OSM / OSMnx, Open-Meteo, and Nominatim

The hackathon materials indicate that:

- the project must match the selected case
- the presentation structure is: task, problem, solution, demo, team
- the defense time is **10 minutes**
- the recommended time split is:
  - **5 minutes** for the presentation
  - **3 minutes** for the technical demo
  - **2 minutes** for questions
- the judging criteria include:
  - relevance and uniqueness of the idea
  - fit to the case
  - practical applicability
  - implementation potential
  - design and functionality
  - technical feasibility
  - completeness at the time of presentation
  - quality of presentation
- the project must be created during the hackathon
- GitHub commit history will be reviewed
- there are mandatory check-in points during the day at **15:00** and **19:00**

Conclusion: the MVP must be **narrow, complete, honest about the data, and stable for demo purposes**.

---

## 2. Project description

**QolayJol** is a mobile urban navigation service that builds not only the shortest walking route, but a **more convenient and accessible route**, taking into account:

- stairs and steps
- slope and terrain
- surface and path quality, if such data exists in the map
- background air conditions
- heat burden

### Target audience for the MVP

- wheelchair users
- elderly users
- parents with strollers
- users sensitive to heat or air pollution

### Core idea

The project does not promise a perfect representation of every street.  
The project provides a **smart and understandable recommendation** based on available open data.

---

## 3. Product goal of the MVP

The user must be able to:

1. open the application
2. choose point A and point B on the map
3. choose a route profile
4. receive 3 walking route options
5. understand why the routes differ from one another

The outcome of the demo must be obvious to the judges within seconds:

- here is the regular route
- here is the more comfortable route
- here is the more accessible route

---

## 4. What is included in the MVP

### 4.1 Mandatory scope

- the Expo mobile application opens and shows a map
- the user chooses point A and point B by tapping on the map
- the user chooses a profile
- the FastAPI server-side component builds several candidate routes
- the system returns 3 routes:
  - **Fast** (`fastest`)
  - **Comfortable** (`comfortable`)
  - **Accessible** (`accessible`)
- the application draws the routes on the map
- each route card shows:
  - distance
  - estimated time
  - a short explanation of the choice
- changing the profile changes the route ranking

### 4.2 Desirable scope

- `My location` button
- data quality indicator
- error handling and fallback behavior when external APIs fail
- display of key route metrics:
  - stairs
  - slope
  - heat score
  - air score

### 4.3 Only if time remains

- address search
- recent routes
- route details screen
- smooth route comparison animation

### 4.4 Out of scope for the MVP

- authentication
- database
- admin panel
- push notifications
- production deployment
- precise shadow modeling from buildings and trees
- training a custom ML model from scratch
- route generation via LLM
- support for all of Kazakhstan on day one

---

## 5. Technology stack

## 5.1 Mobile client

- Expo
- React Native
- TypeScript
- `react-native-maps`
- `expo-location`

### Why use `react-native-maps`

For the MVP, the team must use **`react-native-maps`**, not `expo-maps`, because:

- `expo-maps` is marked as **alpha** in Expo documentation
- `expo-maps` is **not available in Expo Go**
- `react-native-maps` is marked as **Included in Expo Go** in Expo documentation

For a hackathon, this matters more than experimental features: the team needs a stack that runs reliably on a phone and emulator without extra setup.

## 5.2 Server-side component

- Python 3.11+
- FastAPI
- OSMnx
- NetworkX
- `httpx` or `requests`
- local in-memory cache

## 5.3 What not to use

- PostgreSQL
- Redis
- Celery
- Kafka
- a separate routing engine
- a complex multi-service architecture

Reason: this increases the risk of missing the deadline and reduces MVP completeness.

---

## 6. Solution architecture

```text
[Expo application]
  -> select A/B on the map
  -> select profile
  -> send request to the server-side component

[FastAPI]
  -> load the walking graph for the pilot zone
  -> build candidate routes
  -> enrich routes with environmental data
  -> calculate final score
  -> return the top 3 routes

[External sources]
  -> OpenStreetMap / Overpass / OSMnx
  -> Open-Meteo Weather API
  -> Open-Meteo Air Quality API
  -> Open-Meteo Elevation API
  -> Nominatim (optional)
```

---

## 7. Data sources

## 7.1 OpenStreetMap and OSMnx

### What it is used for

- city walking network
- candidate route generation
- route features:
  - `highway=steps`
  - `surface`
  - `smoothness`
  - `sidewalk`
  - `wheelchair`
  - `kerb`
  - `footway`

### What has been confirmed

OpenStreetMap data is available for Kazakhstan.

On March 19, 2026, a control check was performed for an area of Almaty via Overpass. The following were found:

- objects with `wheelchair=*`: **2856**
- objects with `highway=steps`: **944**
- objects with `surface=*`: **10805**
- objects with `smoothness=*`: **613**

This confirms that accessibility and path-quality data exists, but is filled in unevenly.

### Limitation

If a relevant tag is missing, the system must not invent a property for that segment. The server response must return a data-quality indicator.

## 7.2 Open-Meteo Weather API

### What it is used for

- `apparent_temperature`
- `shortwave_radiation`
- `direct_radiation`, if needed
- `sunrise`
- `sunset`

### What has been confirmed

On March 19, 2026, the Weather API returned valid responses for Almaty coordinates. This confirms the source is usable for Kazakhstan.

### Limitation

Weather data is used as a **background description of conditions at departure time**, not as a precise lighting model for each sidewalk.

## 7.3 Open-Meteo Air Quality API

### What it is used for

- `pm2_5`
- `pm10`
- `nitrogen_dioxide`
- `european_aqi`

### What has been confirmed

On March 19, 2026, the Air Quality API returned valid responses for Almaty coordinates. This confirms the source is usable for Kazakhstan.

### Limitation

Air quality data is used as a **background environmental signal**, not as a promise of exact pollution values for every neighboring street.

That is why environmental factors must act as an additional corrective signal in the ranking logic, not as the sole reason a route is chosen.

## 7.4 Open-Meteo Elevation API

### What it is used for

- elevation for a set of coordinates
- approximate route slope estimation

### What has been confirmed

On March 19, 2026, the Elevation API returned valid responses for Almaty coordinates.

### Limitation

Slope estimation via the Elevation API is an estimate based on terrain, not exact geometry for each curb, ramp, or step.

## 7.5 Nominatim

### What it is used for

- address or place search by text query

### Limitation

Nominatim must not be a dependency for the demo. Its usage policy imposes request-rate limits and requires careful caching. Therefore, address search is an additional feature only.

---

## 8. Kazakhstan applicability of the data

### Confirmed as available

- temperature and apparent temperature
- solar radiation
- air quality
- elevation for slope estimation
- OpenStreetMap walking network
- part of the accessibility and surface data for Almaty

### Confirmed as limited

- precision of air-quality differences between neighboring streets
- precision of solar-load differences between neighboring streets
- completeness of `sidewalk`, `surface`, and `wheelchair` tags across all streets
- precision of micro-elevation differences at curb level

### Correct product wording

It is acceptable to say:

- the application accounts for background air conditions
- the application uses an approximate heat-burden model
- the application uses available map-based accessibility data

It is not acceptable to say:

- the application guarantees the safest route
- the application measures exact pollution on every street
- the application knows the condition of every sidewalk

---

## 9. User profiles

Only 3 profiles are included in the MVP:

### 9.1 Default

Balanced profile.

### 9.2 Wheelchair

Priority:

- no stairs
- minimum slope
- preferable surface, if data is available

### 9.3 Heat-sensitive

Priority:

- lower heat burden
- shorter route when all else is equal
- account for background air conditions

Note: profiles for elderly users and parents with strollers do not need to be separate in the MVP. Their scenario is partially covered by the `comfortable` route and the `wheelchair` profile.

---

## 10. User flow

1. The user opens the application.
2. The user sees the map of the pilot zone.
3. The user selects point A and point B on the map.
4. The user selects a profile.
5. The user presses `Build route`.
6. The application sends a request to the server-side component.
7. The server-side component returns 3 routes.
8. The application draws the routes on the map and shows route cards.
9. The user selects a route and reads the explanation.

---

## 11. Requirements for the mobile client

## 11.1 Main screen

Required elements:

- full-screen map
- point A marker
- point B marker
- `My location` button
- profile selector
- `Build route` button
- bottom panel with route cards

## 11.2 Route card

Each route must display:

- route variant name
- distance
- estimated time
- overall score
- 2–4 short explanations

Example explanations:

- `No stairs`
- `Lower slope`
- `Lower heat burden`
- `Better air conditions`
- `Fastest option`

## 11.3 Optional details screen

If time remains, a details screen may be added with a breakdown of:

- distance
- time
- slope
- stairs
- heat burden
- environmental burden
- data quality

## 11.4 UX constraints

- address search must not be mandatory
- the main flow must work without a keyboard
- the core flow should fit into one main screen and one bottom panel
- the application must be usable for a live demo without optional features

---

## 12. Requirements for the server-side component

## 12.1 Graph loading module

At startup, the server-side component must:

- load one walking graph for the pilot zone
- use `network_type="walk"`
- keep the graph in memory
- not reload the graph for every request

### Limitation

The pilot zone must be chosen in advance and remain fixed for all demos.

### Pilot-zone requirement

Before development starts, the team must fix one specific pilot zone in Almaty and use only that zone:

- for graph loading
- for testing
- for demo
- for screenshots and slides

This removes ambiguity and reduces the risk of issues during the defense.

## 12.2 Route generation module

Input:

- `origin.lat`
- `origin.lon`
- `destination.lat`
- `destination.lon`
- `profile`
- `departure_time`

Steps:

1. snap points A and B to the nearest graph nodes
2. build `k = 5..8` candidate routes using `k_shortest_paths`
3. get ordered route edges for analysis
4. calculate route metrics and score
5. return the 3 best options

## 12.3 Route analysis module

For each candidate route, the system must calculate:

- `distance_m`
- `eta_min`
- `stairs_segments_count`
- `stairs_length_m`
- `avg_slope`
- `max_slope`
- `surface_penalty`, if data is available
- `smoothness_penalty`, if data is available
- `air_score`
- `heat_score`
- `total_score`

## 12.4 Environmental enrichment module

The server-side component must use:

- Weather API for heat burden
- Air Quality API for background air conditions
- Elevation API for approximate slope estimation

### Ranking principle

The main differences between routes must be driven by:

- stairs
- slope
- route length
- surface quality, if available

Weather and air data must be used as an **additional corrective signal**, not as the main source of difference between neighboring streets.

### How to calculate environmental factors in the MVP

To keep implementation unambiguous, each route must use the following fixed approach:

1. take three reference points on the route:
   - start
   - middle
   - end
2. round the coordinates for caching
3. fetch weather, air, and elevation values for these points
4. average the values to compute `heat_score` and `air_score`

If the team does not have time to implement three points, the following simplified approach is acceptable:

- route start
- route middle

The same approach must be used consistently for all routes.

## 12.5 Explanation module

Explanations must be template-based, without LLM usage.

Examples:

- `Route without stairs`
- `This route has a lower average slope`
- `This route has lower heat burden`
- `This is the fastest option`

The template-based approach is mandatory because it is:

- faster to implement
- more stable in a demo
- easier to debug
- more predictable for judges

## 12.6 Rules for incomplete map data

If route segments are missing `surface`, `smoothness`, `sidewalk`, or `wheelchair` tags, the system must behave as follows:

- do not penalize the segment for a missing tag
- do not automatically treat the segment as good
- mark the relevant factor as partially unavailable
- pass this status in `data_quality`

This rule is mandatory so the result is not distorted and the model does not overpromise quality.

---

## 13. Route scoring model

## 13.1 General principle

Each candidate route receives a final score:

```text
total_score =
  w_distance * norm_distance +
  w_stairs   * stairs_penalty +
  w_slope    * slope_penalty +
  w_surface  * surface_penalty +
  w_air      * air_penalty +
  w_heat     * heat_penalty
```

The lower the `total_score`, the more preferable the route.

## 13.2 Route types

### Fast (`fastest`)

- prioritize time and length
- minimal consideration of environmental factors

### Comfortable (`comfortable`)

- balance between length, slope, and heat burden

### Accessible (`accessible`)

- maximum penalty for stairs
- high penalty for slope
- consider surface quality, if available

## 13.3 Profile coefficients

### Default

- balanced weights

### Wheelchair

- very high stairs penalty
- high slope penalty
- medium surface penalty

### Heat-sensitive

- high heat penalty
- medium air penalty
- medium route-length penalty

## 13.4 Estimated time

Route time should be estimated heuristically:

- Default: `1.25 m/s`
- Wheelchair: `0.90 m/s`
- Heat-sensitive: `1.05 m/s`

These values may be adjusted after the first working test.

---

## 14. Heat-burden model

Do not use precise shadow modeling in the MVP.

Use a simple approximate model:

```text
heat_burden =
  normalized(apparent_temperature) +
  normalized(shortwave_radiation)
```

Additionally, the system may use:

- departure time
- day or night state via `sunrise` and `sunset`

If `UV` is needed, it may only be added after separately verifying the variable in the selected API mode. It is not required for the base MVP.

---

## 15. Environmental-burden model

Environmental burden should be calculated using:

- `pm2_5`
- `european_aqi`

Rules:

- if both values are available, use an aggregated score
- if only one value is available, use it
- if neither value is available, do not block route generation

When the source is unavailable, show the user a clear message:

`Environmental data is temporarily unavailable. The route was built without this factor.`

---

## 16. API contract

## 16.1 POST `/api/route/build`

### Example request

```json
{
  "origin": { "lat": 43.2389, "lon": 76.8897 },
  "destination": { "lat": 43.2565, "lon": 76.9284 },
  "profile": "wheelchair",
  "departure_time": "2026-03-19T16:00:00+05:00"
}
```

### Example response

```json
{
  "routes": [
    {
      "type": "fastest",
      "coordinates": [
        { "latitude": 43.2389, "longitude": 76.8897 },
        { "latitude": 43.2395, "longitude": 76.8912 }
      ],
      "distance_m": 1850,
      "eta_min": 24,
      "score": 0.61,
      "metrics": {
        "stairs_segments": 1,
        "avg_slope": 0.03,
        "air_score": 0.44,
        "heat_score": 0.52
      },
      "explanations": [
        "Fastest option",
        "Moderate slope"
      ]
    }
  ],
  "data_quality": {
    "surface_available": false,
    "weather_available": true,
    "air_available": true
  }
}
```

## 16.2 Optional methods

- `GET /api/health`
- `GET /api/search`

`/api/search` is not a mandatory MVP method.

---

## 17. Failure behavior

If external data is temporarily unavailable, the system must not fail.

### If Weather API is unavailable

Build routes using:

- distance
- stairs
- slope
- available surface tags

### If Air Quality API is unavailable

Build routes without environmental burden.

### If Elevation API is unavailable

Build routes without slope estimation and use only OSM data for stairs and accessibility.

### If Nominatim is unavailable

Nothing breaks because the main user flow does not depend on text search.

---

## 18. Performance and reliability

Mandatory requirements:

- the graph is loaded once when the server-side component starts
- external API results are cached by rounded coordinates and time intervals
- one server-side process is enough for demo load
- response time must be acceptable for a live presentation

Recommendations:

- use one preselected pilot zone
- do not download new large maps during the defense
- cache environmental data on a coordinate grid

---

## 19. Team organization

## 19.1 Task split

### Team member 1 — mobile client

- map screen
- A and B markers
- profile selection
- polyline rendering
- route cards
- integration with the server-side component

### Team member 2 — server-side component and routing

- graph loading
- snapping to nearest nodes
- candidate route generation
- API response schema

### Team member 3 — environmental data and presentation

- integration of weather, air, and elevation data
- score calculation
- explanation generation
- demo scenario preparation
- slide preparation

## 19.2 Git rules

Given the hackathon requirements:

- the initial commit must appear at the beginning of the work
- commits must be regular and small
- by the 15:00 check-in, a basic working version must exist
- by the 19:00 check-in, a working demo prototype must exist

---

## 20. MVP readiness criteria

The MVP is considered ready only if all conditions below are met:

1. The Expo application runs.
2. The user can choose point A and point B on the map.
3. The user can choose a profile.
4. The server-side component returns 3 routes.
5. The routes are displayed on the map.
6. The route cards explain the differences.
7. At least 4 factors are actually involved in the ranking:
   - distance
   - stairs
   - slope
   - air or heat
8. Changing the profile changes the result.
9. The application remains operational if some data sources fail.
10. The demo can be shown without address search.

---

## 21. Main risks and solutions

## 21.1 Zone too large

**Risk:** graph loading and routing become too heavy.  
**Solution:** use one pilot zone only.

## 21.2 Overpromising precision

**Risk:** judges may ask how precisely the app knows air quality, shadows, and the condition of every sidewalk.  
**Solution:** state the truth in advance:

- the app uses open map data
- the app uses approximate terrain estimation
- environmental data is treated as a background signal
- the interface shows data quality

## 21.3 Dependence on search

**Risk:** address search complicates the demo and may hang.  
**Solution:** the main flow must work through the map only.

## 21.4 It is unclear why the route is smart

**Risk:** judges do not see the logic behind the choice.  
**Solution:** route cards must show 2–4 clear explanations.

---

## 22. Key project wording

**QolayJol** is a mobile accessible urban navigation service that helps users choose not just the shortest route, but a more convenient and safer walking path, taking into account stairs, terrain, and background environmental conditions.

For the hackathon MVP, the project must remain:

- mobile-first
- limited to one zone
- demo-oriented
- honest about the data
- technically complete

---

## 23. Official sources

### Expo

- Expo Maps: <https://docs.expo.dev/versions/latest/sdk/maps/>
- react-native-maps in Expo: <https://docs.expo.dev/versions/latest/sdk/map-view/>
- Expo Location: <https://docs.expo.dev/versions/latest/sdk/location/>

### FastAPI

- FastAPI official docs: <https://fastapi.tiangolo.com/>

### OSM / OSMnx

- OSMnx getting started: <https://osmnx.readthedocs.io/en/stable/getting-started.html>
- OSMnx user reference: <https://osmnx.readthedocs.io/en/stable/user-reference.html>
- Overpass API: <https://wiki.openstreetmap.org/wiki/Overpass_API>
- Wheelchair Routing: <https://wiki.openstreetmap.org/wiki/Wheelchair_routing>
- OSM Accessibility Map: <https://wiki.openstreetmap.org/wiki/OSM_Accessibility_Map>
- Key:wheelchair: <https://wiki.openstreetmap.org/wiki/Key:wheelchair>
- Key:surface: <https://wiki.openstreetmap.org/wiki/Key:surface>
- Key:smoothness: <https://wiki.openstreetmap.org/wiki/Key:smoothness>
- Key:sidewalk: <https://wiki.openstreetmap.org/wiki/Key:sidewalk>
- Key:kerb: <https://wiki.openstreetmap.org/wiki/Key:kerb>

### Open-Meteo

- Weather API: <https://open-meteo.com/en/docs>
- Air Quality API: <https://open-meteo.com/en/docs/air-quality-api>
- Elevation API: <https://open-meteo.com/en/docs/elevation-api>

### Nominatim

- Usage policy: <https://operations.osmfoundation.org/policies/nominatim/>

---

## 24. Final principle

If the team must choose between:

- a questionable but visually attractive feature
- a simple, reliable, demo-ready implementation

the team must choose the **simple, reliable, demo-ready implementation**.

QolayJol’s strength should not be the number of technologies used, but the following:

- clear idea
- precise match to the case
- understandable engineering logic
- working demo
- honest explanation of limitations
