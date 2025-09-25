# Chess and Ring Board Tournament Implementation

## Overview
This implementation modifies the tournament group generation logic to ensure that:
1. Chess tournaments generate exactly 1 group (round-robin format)
2. Ring Board tournaments generate exactly 2 groups with a maximum of 8 teams per group

## Changes Made

### Backend Changes (`services/group_stage_service.py`)

#### Modified Function: `calculate_group_structure`
- Added handling for chess to use single group structure:
  - `chess`
- Modified handling for ring_board to use two-group structure:
  - `ring_board`

## Group Structure Logic

### Single-Group Approach (Round-Robin - Chess)
- Always creates exactly 1 group
- All teams participate in the single group
- Each team plays every other team once
- Number of matches = n × (n-1) ÷ 2 where n is the number of teams
- Winner is determined by standings after all matches are completed

### Two-Group Approach (Ring Board)
- Always creates exactly 2 groups
- Distributes teams as evenly as possible across the 2 groups
- No group will have more than 8 teams
- Qualified teams: 2 teams per group × 2 groups = 4 teams (power of 2)
- Winner is determined by knockout stage with the 4 qualified teams

## Examples

| Sport      | Total Teams | Group Structure | Matches (per group) | Qualified Teams |
|------------|-------------|-----------------|---------------------|-----------------|
| Chess      | 6           | 1 group of 6    | 15                  | 2 (1st, 2nd)    |
| Chess      | 8           | 1 group of 8    | 28                  | 2 (1st, 2nd)    |
| Chess      | 10          | 1 group of 10   | 45                  | 2 (1st, 2nd)    |
| Ring Board | 6           | 2 groups (3, 3) | 3 each              | 4 (2 per group) |
| Ring Board | 10          | 2 groups (5, 5) | 10 each             | 4 (2 per group) |
| Ring Board | 16          | 2 groups (8, 8) | 28 each             | 4 (2 per group) |

## Benefits

1. **Chess**:
   - Simplicity: Single group eliminates complexity of multiple groups
   - Fairness: Every team plays every other team
   - Clear Winner: #1 ranked team after all matches is the clear winner
   - Scalability: Works with any number of teams (6+)
   - Traditional Format: Chess is traditionally played in round-robin format

2. **Ring Board**:
   - Consistency: Follows same structure as morabaraba and lawn tennis
   - Scalability: Works with team counts from 6 to 16 teams
   - Knockout Compatibility: Always produces 4 qualified teams (power of 2) for smooth progression
   - Balance: Distributes teams as evenly as possible across groups
   - Constraints: Ensures no group exceeds 8 teams for manageable competition

## Usage

When generating tournaments:
- **Chess**: The system will create exactly 1 group with all teams in a round-robin format
- **Ring Board**: The system will create exactly 2 groups with a maximum of 8 teams per group
- After group stage completion:
  - Chess: The #1 ranked team is the tournament winner
  - Ring Board: 2 teams from each group qualify for knockout stage (4 total), with eventual knockout winner being the tournament winner