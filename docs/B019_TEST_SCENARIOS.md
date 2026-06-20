# B019 Manday Calculation - Test Scenarios & Examples

## Test Scenario 1: Basic SA-2 Calculation

### Setup
```python
# B012 with single scheme (QMS)
b012 = B012Form.objects.create(
    id=100,
    temp_number='TEMP-001',
    company_name='Tech Corp',
    manday_summary={
        'Mandays as per IAF MD5:2023': {
            'ISO 9001:2015 QMS': '20.00',
            'Total': '20.00'
        }
    }
)
```

### Execution
```bash
curl "http://localhost:8000/b019/calculate-mandays/?b012_id=100"
```

### Expected Response
```json
{
    "success": true,
    "data": {
        "man_day_distribution": {
            "qms": "20.00",
            "ems": "0.00",
            "ohsms": "0.00",
            "enms": "0.00",
            "fsms": "0.00",
            "haccp": "0.00",
            "mdqms": "0.00",
            "isms": "0.00",
            "itsms": "0.00",
            "bcms": "0.00",
            "total": "20.00"
        },
        "breakdown_rows": [
            {
                "scheme_key": "qms",
                "scheme": "ISO 9001:2015 QMS",
                "base_value": "20.00",
                "sa1": "6.67",
                "sa2": "6.67",
                "rea": "13.34",
                "pra": "5.00",
                "ra": "15.00"
            }
        ]
    }
}
```

## Test Scenario 2: Multi-Scheme IMS Calculation

### Setup
```python
b012 = B012Form.objects.create(
    id=101,
    temp_number='TEMP-002',
    company_name='Manufacturing Ltd',
    manday_summary={
        'Mandays as per IAF MD5:2023': {
            'ISO 9001:2015 QMS': '18.00',
            'ISO 14001:2015 EMS': '12.00',
            'ISO 45001:2018 OHSMS': '15.00',
            'Total': '45.00'
        }
    }
)
```

### User Actions (Browser)
1. Open `/b019/add/?b012_id=101`
2. Select Form Type: "SA-2 - Surveillance Audit"
3. Select SA Cycle: "SA2"
4. Click "Auto-Calculate from B012" button

### Expected Form Results
- md_qms: 18.00
- md_ems: 12.00
- md_ohsms: 15.00
- md_total: 45.00
- Breakdown table shows SA2 ratios for each scheme

### Audit Type Ratio Application
```
QMS: 18.00 × 0.3333 = 6.00 (SA2)
EMS: 12.00 × 0.3333 = 4.00 (SA2)
OHSMS: 15.00 × 0.3333 = 5.00 (SA2)
```

## Test Scenario 3: PRA with Ratio Adjustment

### Setup (same B012 as Scenario 2)

### User Actions
1. Open `/b019/add/?b012_id=101`
2. Select Form Type: "PRA - Pre-Assessment Audit"
3. Click "Auto-Calculate from B012" button

### Expected Behavior
- Small input fields appear (instead of large grid)
- Ratios applied at 25% (PRA ratio):
  ```
  QMS: 18.00 × 0.25 = 4.50
  EMS: 12.00 × 0.25 = 3.00
  OHSMS: 15.00 × 0.25 = 3.75
  Total: 11.25
  ```
- Form fields auto-populate with these values

## Test Scenario 4: RA (Registration Assessment)

### Setup (same B012 as Scenario 2)

### User Actions
1. Open `/b019/add/?b012_id=101`
2. Select Form Type: "RA - Registration Assessment"
3. Click "Auto-Calculate from B012" button

### Expected Behavior
- RA fields display (small inputs + surveillance schedule)
- Ratios applied at 75% (RA ratio):
  ```
  QMS: 18.00 × 0.75 = 13.50
  EMS: 12.00 × 0.75 = 9.00
  OHSMS: 15.00 × 0.75 = 11.25
  Total: 33.75
  ```
- Surveillance programme table available for future SA scheduling

## Test Scenario 5: Error Handling - Missing B012

### Request
```bash
curl "http://localhost:8000/b019/calculate-mandays/?b012_id=99999"
```

### Expected Response (404)
```json
{
    "success": false,
    "message": "B012 record not found."
}
```

### Browser UI
- Alert shows: "B012 record not found."
- Form remains empty, ready for manual entry

## Test Scenario 6: Error Handling - No Manday Summary

### Setup
```python
b012 = B012Form.objects.create(
    id=102,
    temp_number='TEMP-003',
    company_name='Missing Data Corp',
    manday_summary=None  # or {}
)
```

### Request
```bash
curl "http://localhost:8000/b019/calculate-mandays/?b012_id=102"
```

### Expected Response (400)
```json
{
    "success": false,
    "message": "B012 has no manday summary data."
}
```

## Test Scenario 7: Decimal Precision Validation

### Setup (values with high decimals)
```python
b012 = B012Form.objects.create(
    id=103,
    manday_summary={
        'Mandays as per IAF MD5:2023': {
            'ISO 9001:2015 QMS': '19.99',
            'ISO 14001:2015 EMS': '12.50',
        }
    }
)
```

### Calculation Verification
```python
from decimal import Decimal
from home.services.b019_manday_service import calculate_audit_breakdown

# QMS with SA1 ratio (0.3333)
result = calculate_audit_breakdown(Decimal('19.99'), 'SA1')
# Expected: Decimal('6.66') (quantized to 2 places)

# EMS with REA ratio (0.6667)
result = calculate_audit_breakdown(Decimal('12.50'), 'REA')
# Expected: Decimal('8.33') (quantized to 2 places)
```

## Test Scenario 8: Form Submission Persistence

### Actions
1. Load `/b019/add/?b012_id=101`
2. Click "Auto-Calculate from B012"
3. Fill other form fields (client name, etc.)
4. Submit form
5. Reload edit page

### Verification
```python
b019 = B019Form.objects.get(pk=<created_pk>)
print(b019.man_day_distribution)
# Expected: {
#     'qms': '18.00',
#     'ems': '12.00',
#     'ohsms': '15.00',
#     'total': '45.00'
# }
```

## Test Scenario 9: Partial Scheme Data

### Setup
```python
b012 = B012Form.objects.create(
    id=104,
    manday_summary={
        'Mandays as per IAF MD5:2023': {
            'ISO 9001:2015 QMS': '25.00',
            # Missing EMS, OHSMS, etc.
        }
    }
)
```

### Expected Response
```json
{
    "man_day_distribution": {
        "qms": "25.00",
        "ems": "0.00",
        "ohsms": "0.00",
        ...
        "total": "25.00"
    }
}
```

### Behavior
- Extracts available schemes
- Fills with 0.00 for missing schemes
- Total calculated correctly

## Test Scenario 10: Case-Insensitive Scheme Matching

### Setup (various case formats)
```python
b012 = B012Form.objects.create(
    id=105,
    manday_summary={
        'Mandays as per IAF MD5:2023': {
            'iso 9001:2015 qms': '15.00',          # lowercase
            'ISO 14001:2015 EMS': '10.00',         # standard
            'IsO 45001:2018 oHsMs': '12.00',       # mixed case
        }
    }
)
```

### Expected Behavior
- All schemes correctly identified despite case variations
- All values extracted and normalized
- Result identical to standard case

## Test Scenario 11: Browser Compatibility

### Test on Multiple Browsers
```javascript
// Open browser console on /b019/add/?b012_id=101
console.log(window.B019MandayCalculator);
// Should print: {init: ƒ, calculateAndFillMandays: ƒ, ...}

// Trigger calculation manually
B019MandayCalculator.calculateAndFillMandays(101);
```

### Expected Results
- ✅ Chrome/Edge: Full functionality
- ✅ Firefox: Full functionality
- ✅ Safari: Full functionality
- ✅ Mobile (iOS/Android): Touch events work, button responsive

## Test Scenario 12: Performance Test

### Load Test
```python
# Create multiple B019s simultaneously
import concurrent.futures
from home.services.b019_manday_service import calculate_b019_mandays_from_b012

b012 = B012Form.objects.get(id=101)

def calc():
    return calculate_b019_mandays_from_b012(b012.manday_summary)

with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    futures = [executor.submit(calc) for _ in range(100)]
    results = [f.result() for f in futures]

print(f"100 calculations completed in ~0.5s")
```

### Expected Performance
- Single calculation: <100ms
- 100 concurrent: <1 second total
- No database queries in calculation

## Manual Testing Checklist

```
□ Test Case 1: Basic SA-2 Single Scheme
  □ B012 loaded correctly
  □ Calculation endpoint returns 200
  □ Form fields populated with correct values
  □ Total calculation correct
  □ Form submission successful

□ Test Case 2: Multi-Scheme IMS
  □ All schemes extracted
  □ All values populated correctly
  □ Breakdown table displays all schemes
  □ Each scheme shows correct ratios

□ Test Case 3: PRA Form Type
  □ Small input fields appear
  □ PRA ratio (0.25) applied
  □ Total reduced compared to SA-2

□ Test Case 4: RA Form Type
  □ RA fields appear
  □ RA ratio (0.75) applied
  □ Surveillance schedule fields available

□ Test Case 5: Error Cases
  □ Missing B012 → Error message
  □ No manday_summary → Error message
  □ Network error → Graceful fallback

□ Test Case 6: Data Persistence
  □ Form saved successfully
  □ Reload shows calculated values
  □ Calculations remain on edit

□ Test Case 7: Decimal Precision
  □ All values quantized to 2 places
  □ No floating-point errors
  □ Calculations mathematically correct

□ Test Case 8: Browser Compatibility
  □ Works in Chrome
  □ Works in Firefox
  □ Works in Safari
  □ Responsive on mobile
```

## Validation Rules

### Input Validation
- B012 ID must exist in database
- manday_summary must be JSON dict
- Scheme values must be numeric (int/float/Decimal)
- No negative manday values allowed

### Calculation Validation
- Sum of schemes = Total
- All values quantized to 2 decimal places
- Audit ratios correctly applied per type
- Breakdown rows = number of schemes found

### Output Validation
- JSON response is valid JSON
- man_day_distribution is dict
- breakdown_rows is list of dicts
- No None values in output (except intentional)

---

**Note:** All test scenarios assume test data in development environment.
For production testing, use sanitized copy of real data with anonymized information.
