# Excel Team Upload Guide

This guide explains how to use the Excel team upload functionality to add multiple teams with municipality, sport, and country information.

## Overview

The system supports uploading teams via Excel files with the following columns:
- **Municipality**: Municipality name (optional, will be prepended to team name)
- **Country**: Country name (optional, stored in database)
- **Sport**: Sport code (required, e.g., netball, soccer, darts)
- **Team Name**: Name of the team (required)
- **Coach**: Coach name (optional)

## Web Interface Usage

### Accessing the Feature

1. Log in as a Main Admin
2. Click on the "Upload Teams" link in the main navigation menu
3. You'll see the upload page with instructions and a sample format

### Uploading Teams

1. Navigate to the "Upload Teams" page
2. Click "Choose File" and select your Excel file
3. Click "Upload and Process"
4. You'll see success or error messages indicating the results

## Command Line Usage

You can also process Excel files directly using the command line:

```bash
python excel_team_upload_demo.py
```

This script will:
1. Create a sample Excel file with the required format
2. Process the file and add teams to the database
3. Verify the content was added correctly

## Excel File Format

The Excel file must have the following columns:

| Column Name | Required | Description |
|-------------|----------|-------------|
| Municipality | No | Municipality name (will be prepended to team name) |
| Country | No | Country name (stored in database) |
| Sport | Yes | Sport code (e.g., netball, soccer, darts) |
| Team Name | Yes | Name of the team |
| Coach | No | Coach name |

### Available Sports

| Sport Code | Sport Name |
|------------|------------|
| netball | Netball |
| netball40 | Netball 40+ |
| soccer | Soccer |
| soccer40 | Soccer 40+ |
| darts | Darts |
| volleyball_female | Volleyball (Female) |
| volleyball_male | Volleyball (Male) |
| volleyball_mixed | Volleyball (Mixed) |
| snooker_singles | Snooker (Singles) |
| snooker_doubles | Snooker (Doubles) |
| lawn_tennis_female | Lawn Tennis (Female) |
| lawn_tennis_male | Lawn Tennis (Male) |
| lawn_tennis_mixed | Lawn Tennis (Mixed) |
| table_tennis_female | Table Tennis (Female) |
| table_tennis_male | Table Tennis (Male) |
| table_tennis_mixed | Table Tennis (Mixed) |
| chess | Chess |
| morabaraba | Morabaraba |
| owela | Owela |
| ring_board | Ring Board |

## Sample Data

```
Municipality,Country,Sport,Team Name,Coach
Johannesburg,South Africa,netball,Lightning Queens,Sarah Johnson
Cape Town,South Africa,soccer,Thunder Strikers,Mike Anderson
Bulawayo,Zimbabwe,darts,Sharp Shooters,Tom Wilson
```

## How It Works

1. The system reads the Excel file using pandas
2. For each row, it:
   - Extracts the municipality, country, sport code, team name, and coach
   - Combines municipality and team name if both are provided
   - Validates that the sport code exists in the database
   - Checks if a team with the same name already exists for that sport
   - Creates a new team record with all provided information
3. All changes are committed to the database in a single transaction

## Error Handling

The system handles various error conditions:

- **Duplicate teams**: Teams with the same name in the same sport are skipped
- **Invalid sport codes**: Rows with invalid sport codes are skipped with a warning
- **Missing required fields**: Rows missing Sport or Team Name are skipped
- **Database errors**: Individual row errors don't stop processing of other rows

Detailed feedback is provided for each row processed, indicating success or the reason for skipping.

## Database Structure

The Team model in the database includes:
- `name`: Team name (including municipality prefix if provided)
- `coach`: Coach name (optional)
- `sport_id`: Foreign key to Sport table
- `country`: Country name (optional)
- `municipality`: Municipality name (optional)

## Best Practices

1. **Data Validation**: Always validate your Excel data before uploading
2. **Backup**: Consider backing up your database before bulk uploads
3. **Testing**: Test with a small sample first
4. **Duplicates**: Check for existing teams to avoid duplicates
5. **Sport Codes**: Use the exact sport codes as defined in the system

## Troubleshooting

### Common Issues

1. **"Invalid sport code" errors**: Check that sport codes match exactly (case-sensitive)
2. **"Missing sport code or team name"**: Ensure required columns have values
3. **"Team already exists"**: Check if teams with those names already exist for those sports

### Getting Help

If you encounter issues:
1. Check the detailed error messages provided
2. Verify your Excel file format matches the sample
3. Contact system administrators for assistance

## Technical Implementation

The Excel upload functionality is implemented in:
- **Route**: `/process_teams_excel` in `app/routes.py`
- **Template**: `app/templates/teams/upload_teams_excel.html`
- **Model**: `Team` model in `app/models.py`

Key features:
- Secure file upload with validation
- Transactional database operations
- Comprehensive error handling and user feedback
- Support for all required data fields (municipality, country, sport, team name, coach)