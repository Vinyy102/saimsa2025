# Tournament Download Features

This document describes the new tournament download functionality that has been implemented in the SAIMSA tournament management system.

## Overview

Two new download features have been added to allow administrators to export tournament data in PDF format:

1. **Match Schedule Download** - Downloads the complete match schedule for a specific tournament
2. **Tournament Results Download** - Downloads match results and standings for a specific tournament

## Features

### 1. Individual Tournament Match Schedule Download

- **Location**: Available on both the main tournament page and tournament management page
- **Format**: PDF document
- **Content**: 
  - Tournament name and sport
  - Match schedule with date/time, teams, venue, stage, and status
  - Each match clearly identified with match ID

### 2. Individual Tournament Results Download

- **Location**: Available on both the main tournament page and tournament management page
- **Format**: PDF document
- **Content**:
  - Tournament name and sport
  - Detailed match results with scores
  - Group standings (for group stage tournaments)
  - Team statistics including played, won, drawn, lost, goals for/against, goal difference, and points

### 3. Existing Download Features (Enhanced)

The existing download features have been maintained and enhanced:
- Download all tournament data (PDF)
- Download all matches (PDF)

## How to Use

### From Tournament Management Page
1. Navigate to the Tournament Management section
2. Scroll to the "Individual Tournament Downloads" section
3. Find the tournament you want to download data for
4. Click either:
   - "📅 Match Schedule" to download the match schedule
   - "🏆 Results" to download the results and standings

### From Main Tournament Page
1. Navigate to the main Tournament page
2. Look for the "Existing Tournaments" section
3. Find the tournament you want to download data for
4. Click either:
   - "📅 Schedule" to download the match schedule
   - "🏆 Results" to download the results and standings

## Technical Implementation

### New Routes Added

1. `/download_tournament_matches/<int:tournament_id>` - Download match schedule for a specific tournament
2. `/download_tournament_results/<int:tournament_id>` - Download results and standings for a specific tournament

### Security

- All download routes are protected with `@login_required` decorator
- Only users with appropriate permissions can download tournament data
- Routes validate user permissions against the sport binding

### File Naming

- Match schedules: `tournament_{tournament_id}_matches.pdf`
- Tournament results: `tournament_{tournament_id}_results.pdf`

## Benefits

1. **Easy Data Export**: Administrators can quickly export tournament data for sharing or record-keeping
2. **Professional Format**: PDF format ensures consistent presentation across different devices
3. **Comprehensive Information**: Both schedule and results are available for complete tournament documentation
4. **Per-Tournament Granularity**: Download data for individual tournaments rather than all tournaments at once
5. **Standings Included**: Results download includes group standings for better tournament analysis

## Requirements

- ReportLab library for PDF generation
- Flask framework for web routing
- Database with tournaments, matches, and teams properly configured