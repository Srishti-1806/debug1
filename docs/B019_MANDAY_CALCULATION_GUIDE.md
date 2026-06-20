# B019 Manday Calculation System - Integration Guide

## Overview
This document describes the complete B019 manday distribution auto-calculation system that integrates B012 form data with B019 manday calculations.

## Architecture Components

### 1. Backend Service Layer (`home/services/b019_manday_service.py`)
**Purpose:** Reusable Django service for calculating B019 manday distributions from B012 data.

**Key Components:**
- Scheme mappings (QMS, EMS, OHSMS, EnMS, FSMS, HACCP, MD-QMS, ISMS, ITSMS, BCMS)
- Audit ratios (SA1=0.3333, SA2=0.3333, REA=0.6667, PRA=0.25, RA=0.75)
- Safe decimal handling with precision quantization
- Case-insensitive scheme name matching

**Main Functions:**
```python
calculate_b019_mandays_from_b012(b012_manday_summary, row_label='Mandays as per IAF MD5:2023')
    Returns: {
        'man_day_distribution': {...},  # Dict for B019Form.man_day_distribution JSONField
        'breakdown_rows': [...],         # List of scheme breakdown calculations
        'scheme_mandays': {...}          # Raw extracted scheme values
    }
```

### 2. Django View Endpoint (`home/views/market_views/b019_view.py`)
**Function:** `b019_calculate_mandays(request)`

**Route:** `/b019/calculate-mandays/` (URL name: `b019_calculate_mandays`)

**Method:** GET

**Query Parameters:**
- `b012_id` (required): Integer ID of the B012Form instance

**Response Format:**
```json
{
    "success": true,
    "data": {
        "man_day_distribution": {
            "qms": "15.00",
            "ems": "10.00",
            "ohsms": "12.00",
            ...
            "total": "100.00"
        },
        "breakdown_rows": [
            {
                "scheme_key": "qms",
                "scheme": "ISO 9001:2015 QMS",
                "base_value": "15.00",
                "sa1": "5.00",
                "sa2": "5.00",
                "rea": "10.00",
                "pra": "3.75",
                "ra": "11.25"
            },
            ...
        ],
        "scheme_mandays": {...}
    }
}
```

**Error Response:**
```json
{
    "success": false,
    "message": "Error description here"
}
```

### 3. JavaScript Client Module (`static/js/b019_manday_calculator.js`)
**Purpose:** Client-side auto-calculation and form field population.

**Main Class:** `B019MandayCalculator`

**Methods:**
- `init()`: Initialize event listeners
- `calculateAndFillMandays(b012Id)`: Fetch from backend and populate form
- `applyCalculatedMandays(calculationData)`: Apply data to form fields
- `fillDistributionFields(distribution)`: Fill scheme input fields
- `populateBreakdownTable(breakdownRows)`: Update breakdown table
- `recalculateTotals()`: Recalculate manday totals

**Events:**
- Auto-calculate button click: `#autoCalculateMandaysButton`
- B012 selection change: Triggers recalculation
- Form field input: Updates total calculations

### 4. Template Integration (`templates/pages/marketing/B019/b019_form_add.html`)
**Changes:**
1. Added auto-calculate button next to "Man-day Distribution (Scheme Wise)" heading
   - Button ID: `autoCalculateMandaysButton`
   - Classes: `btn btn-sm btn-info`
   - Icon: FontAwesome calculator icon

2. Included JavaScript module: `{% static 'js/b019_manday_calculator.js' %}`

3. Hidden JSON fields for form submission:
   - `man_day_distribution_json`
   - `sa_programme_header_json`
   - `sa_programme_checklist_json`
   - `ra_surveillance_programme_json`

### 5. URL Routing (`home/urls/market_url/b019_url.py`)
**New Route:**
```python
path('b019/calculate-mandays/', b019_view.b019_calculate_mandays, name='b019_calculate_mandays'),
```

## Usage Flow

### Step 1: User Selects B012 Source
User selects a B012 form from the dropdown or it's pre-populated from URL parameter.

### Step 2: Auto-Calculate Button Click
```javascript
// Triggered by button click or programmatically
B019MandayCalculator.calculateAndFillMandays(b012Id)
```

### Step 3: Backend Calculation
```
GET /b019/calculate-mandays/?b012_id=123
```
Server retrieves B012 record, extracts manday_summary, calculates distributions.

### Step 4: Form Population
JavaScript receives calculation results and:
1. Fills individual scheme input fields (`md_qms`, `md_ems`, etc.)
2. Updates breakdown table with per-scheme calculations
3. Calculates and displays totals
4. Updates hidden JSON fields for form submission

### Step 5: Form Submission
When user submits the form:
```javascript
// Form submit handler already in template serializes:
- man_day_distribution: Scheme-wise manday values
- sa_programme_header: SA frequency details
- sa_programme_checklist: Activity checkboxes
- ra_surveillance_programme: RA schedule (if applicable)
```

## API Integration Example

### Request
```bash
curl -X GET "http://localhost:8000/b019/calculate-mandays/?b012_id=1" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "X-Requested-With: XMLHttpRequest"
```

### Response (Success)
```json
{
    "success": true,
    "data": {
        "man_day_distribution": {
            "qms": "15.00",
            "ems": "8.50",
            "ohsms": "12.00",
            "enms": "6.00",
            "fsms": "5.50",
            "haccp": "4.00",
            "mdqms": "20.00",
            "isms": "7.50",
            "itsms": "8.00",
            "bcms": "3.50",
            "total": "90.00"
        },
        "breakdown_rows": [
            {
                "scheme_key": "qms",
                "scheme": "ISO 9001:2015 QMS",
                "base_value": "15.00",
                "sa1": "5.00",
                "sa2": "5.00",
                "rea": "10.00",
                "pra": "3.75",
                "ra": "11.25"
            },
            {
                "scheme_key": "ems",
                "scheme": "ISO 14001:2015 EMS",
                "base_value": "8.50",
                "sa1": "2.83",
                "sa2": "2.83",
                "rea": "5.67",
                "pra": "2.13",
                "ra": "6.38"
            }
        ],
        "scheme_mandays": {
            "qms": 15.0,
            "ems": 8.5,
            "ohsms": 12.0,
            ...
        }
    }
}
```

### Response (Error)
```json
{
    "success": false,
    "message": "B012 record not found."
}
```

## Error Handling

### Client-Side
- Missing B012 ID: Shows alert "Please select a B012 form first."
- Network errors: Displays error message with 5-second auto-dismiss
- Graceful fallback: Manual form entry still available

### Server-Side
- Missing B012: Returns 404 with "B012 record not found"
- No manday_summary: Returns 400 with "B012 has no manday summary data"
- Calculation errors: Returns 500 with error details
- JSON serialization: Automatic Decimal→String conversion

## Decimal Precision

All calculations use Python's `decimal.Decimal` for precision:
- **Quantized to:** 2 decimal places
- **Formula for audit ratios:**
  - SA1: base_value × Decimal('0.3333')
  - SA2: base_value × Decimal('0.3333')
  - REA: base_value × Decimal('0.6667')
  - PRA: base_value × Decimal('0.25')
  - RA: base_value × Decimal('0.75')

## Form Field Mapping

| Form Type | Distribution Fields | Small Input Fields |
|-----------|---------------------|-------------------|
| SA-2 | `.man-day-input` (11 cols) | Hidden |
| PRA/RA | Hidden | `.man-day-input-small` (11 cols) |

## JSON Field Serialization

The form automatically serializes calculations to hidden JSON fields on submit:

```javascript
man_day_distribution_json = JSON.stringify({
    qms: 15.00,
    ems: 8.50,
    ...
    total: 90.00
})
```

These JSON strings are parsed server-side and saved to B019Form.man_day_distribution JSONField.

## Testing Checklist

- [ ] Create B012 form with manday_summary data
- [ ] Create B019 form with B012 source
- [ ] Click "Auto-Calculate from B012" button
- [ ] Verify scheme fields populated correctly
- [ ] Verify total calculation is correct
- [ ] Verify breakdown table displays all rows
- [ ] Select different audit types (SA1, SA2, REA)
- [ ] Verify ratios applied correctly
- [ ] Submit form and verify data persists
- [ ] Edit B019 form and verify calculations reload

## Troubleshooting

### Button not appearing
- Check template: Verify `#autoCalculateMandaysButton` exists
- Check JavaScript: Verify `b019_manday_calculator.js` is loaded
- Browser console: Look for JavaScript errors

### No calculation results
- Verify B012 ID is set: Check `#b012_id_hidden` value
- Check B012 data: Ensure `manday_summary` JSONField is populated
- Browser network tab: Verify `/b019/calculate-mandays/` request returns 200
- Server logs: Check for exceptions in Django logs

### Calculations appear but don't persist
- Verify hidden JSON fields are populated before submit
- Check form POST data: Verify `man_day_distribution_json` is sent
- Server-side form validation: Check for validation errors
- Database: Verify B019Form instance was created/updated

## Performance Notes

- Calculation is performed server-side (safe, auditable)
- Client-side form population is instant after receiving results
- No database queries in calculation service (pure calculation)
- Decimal handling prevents floating-point precision errors

## Security Considerations

- Endpoint requires `@login_required` decorator
- B012 ID validated against user's accessible records
- All calculations server-side (client input not trusted)
- JSON serialization handles special numeric types safely

## Future Enhancements

- [ ] Add audit history/changelog for manday modifications
- [ ] Implement manday deviation alerts (if > 10% variance)
- [ ] Add batch calculation for multiple B019s
- [ ] Export breakdown reports as PDF
- [ ] Integration with resource planning module
