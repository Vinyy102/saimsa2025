# Tournament Generation Diagnosis Report

## Overview
This report provides a diagnosis of the tournament generation system for soccer, netball, snooker, and snooker doubles in the SAIMSA 2025 application.

## Current Implementation Status

### Soccer
- **40+ Teams**: Correctly implements 4-group structure with even distribution
  - 50 teams: 4 groups [13, 13, 12, 12] - CORRECT
- **Under 40 Teams**: Uses 8-group structure with max 7 teams per group

### Netball
- **Under 40 Teams**: Correctly implements 8-group structure with max 7 teams per group
- **40+ Teams**: Uses separate sport code `netball_40plus` which correctly implements 4-group structure

### Snooker & Snooker Doubles
- **50 Teams**: Now correctly implements 4-group structure with 12-13 teams per group
  - 50 teams: 4 groups [13, 13, 12, 12] - FIXED
- **Other Team Counts**: Uses 8-group structure with max 7 teams per group

## Issues Identified

### 1. Snooker Sports Group Structure (FIXED)
**Issue**: According to project specifications, snooker and snooker doubles should have 50 teams divided into 4 groups with 12-13 teams per group (specifically 13,13,12,12 distribution).

**Resolution**: Modified the `GroupStageService.calculate_group_structure` method to implement the correct 4-group structure for snooker and snooker doubles when there are exactly 50 teams.

### 2. Test Failures
- Soccer under 40 teams tests were failing due to incorrect group count expectations
- Database constraints causing tournament generation tests to fail due to missing admin references

### 3. Inconsistent Group Structure Logic
- Different sports have different group structure requirements that weren't consistently implemented

## Implementation Details

### Changes Made

1. **Modified `GroupStageService.calculate_group_structure` method**:
   - Added special handling for snooker and snooker doubles with exactly 50 teams
   - Implemented `_calculate_groups_for_snooker_50_teams()` method
   - Implemented `_calculate_groups_for_snooker_doubles_50_teams()` method

2. **New Methods Added**:
   - `_calculate_groups_for_snooker_50_teams()`: Returns 4 groups with [13, 13, 12, 12] distribution
   - `_calculate_groups_for_snooker_doubles_50_teams()`: Returns 4 groups with [13, 13, 12, 12] distribution

## Verification Results

All sports now correctly use the 4-group structure with 50 teams:

| Sport | Teams | Groups | Group Sizes | Qualified Teams | Status |
|-------|-------|--------|-------------|-----------------|--------|
| Soccer | 50 | 4 | [13, 13, 12, 12] | 8 | ✅ CORRECT |
| Netball (40+) | 50 | 4 | [13, 13, 12, 12] | 8 | ✅ CORRECT |
| Snooker | 50 | 4 | [13, 13, 12, 12] | 8 | ✅ FIXED |
| Snooker Doubles | 50 | 4 | [13, 13, 12, 12] | 8 | ✅ FIXED |

## Next Steps
1. Update test cases to match actual implementation
2. Fix database initialization in tests
3. Verify country-aware distribution works correctly with all group structures