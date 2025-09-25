# Excel Team Upload Instructions

This document explains how to use the Excel team upload feature to add multiple teams across different sports at once.

## Accessing the Feature

1. Log in as a Main Admin
2. Click on the "Upload Teams" link in the main navigation menu
3. You'll see the upload page with instructions and a sample format

## Excel File Format

The Excel file must have the following columns:
- **Municipality**: Municipality name (optional, will be prepended to team name)
- **Country**: Country name (optional)
- **Sport**: Sport code (e.g., netball, soccer, darts)
- **Team Name**: Name of the team
- **Coach**: Coach name (optional)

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

## Creating Your Excel File

1. Create a new Excel file
2. In the first row, add the column headers: Municipality, Country, Sport, Team Name, Coach
3. Add your team data in the rows below
4. Save the file as .xlsx format

## Uploading Teams

1. Navigate to the "Upload Teams" page
2. Click "Choose File" and select your Excel file
3. Click "Upload and Process"
4. You'll see success or error messages indicating the results

## Sample Data

```
Municipality,Country,Sport,Team Name,Coach
Johannesburg,South Africa,netball,Lightning Queens,Sarah Johnson
Cape Town,South Africa,soccer,Thunder Strikers,Mike Anderson
Bulawayo,Zimbabwe,darts,Sharp Shooters,Tom Wilson
```

## Error Handling

- Teams with duplicate names in the same sport will be skipped
- Invalid sport codes will be skipped with a warning
- Rows with missing Sport or Team Name will be skipped
- The system will show detailed feedback about what was processed