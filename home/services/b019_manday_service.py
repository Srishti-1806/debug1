"""
B019 Manday Distribution calculation service.
Provides logic to auto-fill B019 manday distribution from B012 manday summary.
"""

import decimal
from typing import Dict, List, Tuple, Optional


# Scheme mapping: B019 scheme code -> B012 column name patterns
SCHEME_MAPPING = {
    'qms': ['ISO 9001', 'QMS'],
    'ems': ['ISO 14001', 'EMS'],
    'ohsms': ['OHSMS', 'ISO 45001'],
    'enms': ['ISO 50001', 'EnMS'],
    'fsms': ['ISO 22000', 'FSMS'],
    'haccp': ['HACCP'],
    'fssc': ['FSSC 22000', 'FSSC'],
    'mdqms': ['MD-QMS', 'MDQMS'],
    'isms': ['ISO 27001', 'ISMS'],
    'itsms': ['ISO 27035', 'ITSMS'],
    'bcms': ['ISO 22301', 'BCMS'],
    'tpi': ['TPI'],
    'fssai': ['FSSAI', 'Fssai'],
}

# Audit type ratios for manday breakdown
AUDIT_RATIOS = {
    'SA1': decimal.Decimal('0.3333'),  # 1/3
    'SA2': decimal.Decimal('0.3333'),  # 1/3
    'REA': decimal.Decimal('0.6667'),  # 2/3
    'PRA': decimal.Decimal('0.25'),    # 1/4
    'RA': decimal.Decimal('0.75'),     # 3/4
}

# Display names for schemes
SCHEME_DISPLAY_NAMES = {
    'qms': 'MD-QMS',
    'ems': 'EMS',
    'ohsms': 'OHSMS',
    'enms': 'EnMS',
    'fsms': 'FSMS',
    'haccp': 'HACCP',
    'fssc': 'FSSC',
    'mdqms': 'MD-QMS',
    'isms': 'ISMS',
    'itsms': 'ITSMS',
    'bcms': 'BCMS',
    'tpi': 'TPI',
    'fssai': 'FSSAI',
}


def normalize_text(text: str) -> str:
    """Normalize text for case-insensitive matching."""
    return text.strip().lower() if text else ''


def find_scheme_in_headers(headers: List[str], scheme_key: str) -> Optional[int]:
    """
    Find column index matching the given scheme key.
    
    Args:
        headers: List of column header strings from B012
        scheme_key: Scheme code (e.g., 'qms', 'ems', 'tpi')
    
    Returns:
        Column index if found, None otherwise
    """
    if not headers or scheme_key not in SCHEME_MAPPING:
        return None
    
    patterns = SCHEME_MAPPING[scheme_key]
    normalized_patterns = [normalize_text(p) for p in patterns]
    
    for idx, header in enumerate(headers):
        normalized_header = normalize_text(header)
        for pattern in normalized_patterns:
            if pattern in normalized_header:
                return idx
    
    return None


def extract_manday_value(value) -> Optional[decimal.Decimal]:
    """
    Safely extract and convert manday value to Decimal.
    
    Args:
        value: Raw value from B012 (str, int, float, or Decimal)
    
    Returns:
        Decimal value or None if conversion fails
    """
    if value is None or value == '':
        return None
    
    try:
        if isinstance(value, decimal.Decimal):
            return value
        if isinstance(value, (int, float)):
            return decimal.Decimal(str(value))
        if isinstance(value, str):
            return decimal.Decimal(value.strip())
    except (decimal.InvalidOperation, ValueError, TypeError):
        pass
    
    return None


def round_decimal(value: Optional[decimal.Decimal], places: int = 2) -> Optional[decimal.Decimal]:
    """
    Round decimal value to specified places.
    
    Args:
        value: Decimal value
        places: Number of decimal places
    
    Returns:
        Rounded Decimal or None
    """
    if value is None:
        return None
    
    quantize_value = decimal.Decimal(10) ** -places
    return value.quantize(quantize_value)


def calculate_audit_breakdown(
    manday_value: decimal.Decimal,
    audit_type: str
) -> Optional[decimal.Decimal]:
    """
    Calculate manday for specific audit type using ratio.
    
    Args:
        manday_value: Base manday value
        audit_type: Audit type (SA1, SA2, REA, PRA, RA)
    
    Returns:
        Calculated manday value rounded to 2 decimals
    """
    if manday_value is None or audit_type not in AUDIT_RATIOS:
        return None
    
    ratio = AUDIT_RATIOS[audit_type]
    calculated = manday_value * ratio
    return round_decimal(calculated, 2)


def fetch_scheme_mandays_from_b012(
    b012_manday_summary: Dict,
    row_label: str = 'Mandays as per IAF MD5:2023'
) -> Dict[str, Optional[decimal.Decimal]]:
    """
    Extract scheme-wise manday values from B012 manday summary.
    
    Args:
        b012_manday_summary: B012 manday_summary JSON structure
        row_label: Label of the row to extract (usually 'Mandays as per IAF MD5:2023')
    
    Returns:
        Dict mapping scheme_key -> manday_value (e.g., {'qms': 7.0, 'ems': 6.0})
    """
    result = {}
    
    if not isinstance(b012_manday_summary, dict):
        return result
    
    # Get rows from manday_summary - support both list and dict shapes
    rows = b012_manday_summary.get('rows', [])

    # If rows is a dict (observed in some B012 structures), search for an
    # entry that likely contains the MD5 values (keys like 'md5', 'after', etc.)
    target_row_map = None
    if isinstance(rows, dict):
        # Prefer rows whose key indicates MD5 explicitly (most authoritative)
        preferred = None
        fallback = None

        for rkey, rval in rows.items():
            if not isinstance(rval, dict):
                continue
            key_text = normalize_text(rkey)
            # exact MD5 indicator
            if 'md5' in key_text or 'iaf md5' in key_text:
                preferred = rval
                break
            # candidate for fallback if it contains scheme-like keys
            sample_keys = list(rval.keys())[:5]
            joined = ' '.join([normalize_text(k) for k in sample_keys])
            if any(pat.lower() in joined for pat in ['iso', 'qms', 'ems', 'haccp', 'fsms', 'isms']):
                # prefer 'after' rows only if no explicit md5 row found
                if 'after' in key_text:
                    fallback = rval if fallback is None else fallback
                elif 'manday' in key_text or 'md' in key_text:
                    fallback = fallback or rval
                else:
                    fallback = fallback or rval

        target_row_map = preferred or fallback
        # If not found, no data
        if not target_row_map:
            return result
        # If not found, no data
        if not target_row_map:
            return result

        # Extract by matching scheme patterns against the map keys
        for scheme_key in SCHEME_MAPPING.keys():
            found = None
            for map_key, map_val in target_row_map.items():
                if any(normalize_text(p) in normalize_text(map_key) for p in SCHEME_MAPPING[scheme_key]):
                    found = extract_manday_value(map_val)
                    break
            result[scheme_key] = found
        return result

    # If rows is a list, keep previous behavior
    if not isinstance(rows, list):
        return result

    # Find the target row
    target_row = None
    for row in rows:
        if not isinstance(row, dict):
            continue
        row_label_val = row.get('label') or row.get('row_label') or ''
        if normalize_text(row_label_val) == normalize_text(row_label):
            target_row = row
            break

    if not target_row:
        return result

    # Get headers
    headers = b012_manday_summary.get('headers', [])
    if not isinstance(headers, list):
        return result

    # Extract values for each scheme
    for scheme_key in SCHEME_MAPPING.keys():
        col_idx = find_scheme_in_headers(headers, scheme_key)
        if col_idx is None:
            result[scheme_key] = None
            continue
        
        # Get value from target row at column index
        row_values = target_row.get('values') or []
        if col_idx < len(row_values):
            extracted = extract_manday_value(row_values[col_idx])
            result[scheme_key] = extracted
        else:
            result[scheme_key] = None
    
    return result


def build_man_day_distribution(
    scheme_mandays: Dict[str, Optional[decimal.Decimal]]
) -> Dict:
    """
    Build B019 man_day_distribution from scheme mandays.
    
    Args:
        scheme_mandays: Dict from fetch_scheme_mandays_from_b012
    
    Returns:
        Dict ready to store in B019Form.man_day_distribution
    """
    distribution = {}
    total = decimal.Decimal('0')
    
    for scheme_key, value in scheme_mandays.items():
        if value is not None:
            rounded = round_decimal(value, 2)
            distribution[scheme_key] = rounded
            total += rounded
        else:
            distribution[scheme_key] = None
    
    distribution['total'] = round_decimal(total, 2)
    return distribution


def build_manday_breakdown_rows(
    scheme_mandays: Dict[str, Optional[decimal.Decimal]]
) -> List[Dict]:
    """
    Build Initial vs Quoted breakdown rows for each scheme and audit type.
    
    Args:
        scheme_mandays: Dict from fetch_scheme_mandays_from_b012
    
    Returns:
        List of breakdown rows with structure:
        [
            {
                'scheme': 'QMS',
                'base_value': 7.00,
                'sa1': 2.33,
                'sa2': 2.33,
                'rea': 4.67,
                'pra': 1.75,
                'ra': 5.25,
            },
            ...
        ]
    """
    breakdown_rows = []
    
    for scheme_key, base_value in scheme_mandays.items():
        if base_value is None:
            continue
        
        row = {
            'scheme': SCHEME_DISPLAY_NAMES.get(scheme_key, scheme_key.upper()),
            'scheme_key': scheme_key,
            'base_value': round_decimal(base_value, 2),
            'sa1': calculate_audit_breakdown(base_value, 'SA1'),
            'sa2': calculate_audit_breakdown(base_value, 'SA2'),
            'rea': calculate_audit_breakdown(base_value, 'REA'),
            'pra': calculate_audit_breakdown(base_value, 'PRA'),
            'ra': calculate_audit_breakdown(base_value, 'RA'),
        }
        breakdown_rows.append(row)
    
    return breakdown_rows


def calculate_b019_mandays_from_b012(
    b012_manday_summary: Dict,
    row_label: str = 'Mandays as per IAF MD5:2023'
) -> Dict:
    """
    Complete auto-calculation from B012 to B019 format.
    
    Args:
        b012_manday_summary: B012 manday_summary JSON
        row_label: Row label to extract
    
    Returns:
        Dict with keys:
        - 'man_day_distribution': Dict for B019Form.man_day_distribution
        - 'breakdown_rows': List of breakdown rows for display
        - 'scheme_mandays': Raw extracted scheme values
    """
    scheme_mandays = fetch_scheme_mandays_from_b012(
        b012_manday_summary,
        row_label
    )
    
    man_day_distribution = build_man_day_distribution(scheme_mandays)
    breakdown_rows = build_manday_breakdown_rows(scheme_mandays)
    
    return {
        'man_day_distribution': man_day_distribution,
        'breakdown_rows': breakdown_rows,
        'scheme_mandays': scheme_mandays,
    }
