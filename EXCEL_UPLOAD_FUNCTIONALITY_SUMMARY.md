# Excel Upload Functionality Summary

## Overview

The SAIMSA 2025 system includes a robust Excel upload functionality that allows administrators to bulk upload team information with municipality, sport, and country data. This feature streamlines the process of adding multiple teams across different sports.

## Supported Data Fields

The Excel upload functionality supports the following columns:

| Column Name | Required | Description |
|-------------|----------|-------------|
| **Municipality** | No | Municipality name that will be prepended to the team name |
| **Country** | No | Country name (stored in the database for reporting and grouping) |
| **Sport** | Yes | Sport code (e.g., netball, soccer, darts) |
| **Team Name** | Yes | Name of the team |
| **Coach** | No | Coach name |

## How It Works

### 1. File Format
- The system accepts Excel files in `.xlsx` or `.xls` format
- The first row must contain column headers
- All required columns must be present (Sport and Team Name)

### 2. Data Processing
When an Excel file is uploaded, the system:

1. **Reads the Excel file** using pandas library
2. **Processes each row** sequentially:
   - Extracts all field values
   - Combines Municipality and Team Name if both are provided
   - Validates that required fields are present
   - Validates that the Sport code exists in the system
   - Checks for duplicate teams (same name in same sport)
   - Creates team records with all provided information
3. **Commits to database** in a single transaction for data consistency

### 3. Data Storage
The Team model in the database stores:
- `name`: Full team name (including municipality prefix if provided)
- `coach`: Coach name (if provided)
- `sport_id`: Foreign key linking to the Sport
- `country`: Country name (if provided)
- `municipality`: Municipality name (if provided)

## Web Interface Usage

### Accessing the Feature
1. Log in as a Main Admin
2. Click on the "Upload Teams" link in the main navigation menu

### Uploading Teams
1. Navigate to the "Upload Teams" page
2. Click "Choose File" and select your Excel file
3. Click "Upload and Process"
4. View detailed feedback about the upload process

## Sample Excel Format

```
Municipality,Country,Sport,Team Name,Coach
Johannesburg,South Africa,netball,Lightning Queens,Sarah Johnson
Cape Town,South Africa,soccer,Thunder Strikers,Mike Anderson
Bulawayo,Zimbabwe,darts,Sharp Shooters,Tom Wilson
```

## Error Handling

The system provides comprehensive error handling:

- **Missing required fields**: Rows missing Sport or Team Name are skipped with clear warnings
- **Invalid sport codes**: Rows with unrecognized sport codes are skipped with a list of valid codes
- **Duplicate teams**: Teams that already exist are skipped to prevent duplicates
- **Processing errors**: Individual row errors don't stop processing of other rows
- **Detailed feedback**: Each row is reported with success or specific error information

## Available Sports

The system supports the following sports (sport codes in parentheses):

- Netball (netball)
- Netball 40+ (netball40)
- Soccer (soccer)
- Soccer 40+ (soccer40)
- Darts (darts)
- Volleyball (Female) (volleyball_female)
- Volleyball (Male) (volleyball_male)
- Volleyball (Mixed) (volleyball_mixed)
- Snooker (Singles) (snooker_singles)
- Snooker (Doubles) (snooker_doubles)
- Lawn Tennis (Female) (lawn_tennis_female)
- Lawn Tennis (Male) (lawn_tennis_male)
- Lawn Tennis (Mixed) (lawn_tennis_mixed)
- Table Tennis (Female) (table_tennis_female)
- Table Tennis (Male) (table_tennis_male)
- Table Tennis (Mixed) (table_tennis_mixed)
- Chess (chess)
- Morabaraba (morabaraba)
- Owela (owela)
- Ring Board (ring_board)

## Best Practices

1. **Data Validation**: Always validate your Excel data before uploading
2. **Backup**: Consider backing up your database before bulk uploads
3. **Testing**: Test with a small sample first
4. **Duplicates**: Check for existing teams to avoid duplicates
5. **Sport Codes**: Use the exact sport codes as defined in the system

## Technical Implementation

The Excel upload functionality is implemented in:
- **Route**: `/process_teams_excel` in `app/routes.py`
- **Template**: `app/templates/teams/upload_teams_excel.html`
- **Model**: `Team` model in `app/models.py`

Key technical features:
- Secure file upload with validation
- Transactional database operations
- Comprehensive error handling and user feedback
- Support for all required data fields (municipality, country, sport, team name, coach)

## Testing

The system includes test scripts to verify functionality:
- `simple_excel_test.py`: Demonstrates Excel processing without database dependencies
- `test_excel_municipality_upload.py`: Comprehensive unit tests for Excel upload functionality

## Conclusion

The Excel upload functionality provides an efficient way to add multiple teams with municipality, sport, and country information. The system handles data validation, duplicate prevention, and provides detailed feedback to ensure successful uploads.