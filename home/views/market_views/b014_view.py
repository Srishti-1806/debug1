from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render

from home.models.b014_models import B014Checklist
from home.models.b004_models import B004AuditPlan
from home.services.b004_auditor_access import (
    assigned_b004_queryset_for_user,
    is_b004_auditor_user,
    is_b004_internal_user,
)
from home.views.market_views.b030_view import _attach_b001_standard, _format_standard


B014_SECTION_KEYS = (
    "b014_section_1_status",
    "b014_section_2_status",
    "b014_section_3_status",
    "b014_section_4_status",
    "b014_section_5_status",
    "b014_section_6_status",
    "b014_section_7_status",
    "b014_section_7_recertification_status",
    "b014_section_8_status",
    "b014_section_9_status",
    "b014_section_10_status",
)
B014_QUESTION_KEYS = (
    "b014_q_1_1",
    "b014_q_1_2",
    "b014_q_1_3",
    "b014_q_1_4",
    "b014_q_1_5",
    "b014_q_1_6",
    "b014_q_1_7",
    "b014_q_1_8",
    "b014_q_1_9",
    "b014_q_1_10",
    "b014_q_1_11",
    "b014_q_2_1",
    "b014_q_2_2",
    "b014_q_2_3",
    "b014_q_2_4",
    "b014_q_2_5",
    "b014_q_2_6",
    "b014_q_2_7",
    "b014_q_3_1",
    "b014_q_3_2",
    "b014_q_3_3",
    "b014_q_4_1",
    "b014_q_4_2",
    "b014_q_4_3",
    "b014_q_5_1",
    "b014_q_5_2",
    "b014_q_5_3",
    "b014_q_5_4",
    "b014_q_6_1",
    "b014_q_6_2",
    "b014_q_6_3",
    "b014_q_6_4",
    "b014_q_6_5",
    "b014_q_6_6",
    "b014_q_6_7",
    "b014_q_6_8",
    "b014_q_6_9",
    "b014_q_6_10",
    "b014_q_6_11",
    "b014_q_7_advance_notice",
    "b014_q_7_1",
    "b014_q_7_2",
    "b014_q_7_3",
    "b014_q_7_4",
    "b014_q_7_5",
    "b014_q_7_6",
    "b014_q_7_7",
    "b014_q_7_8",
    "b014_q_7_9",
    "b014_q_7_10",
    "b014_q_7_11",
    "b014_q_7_12",
    "b014_q_7_13",
    "b014_q_7_14",
    "b014_q_8_1",
    "b014_q_8_2",
    "b014_q_8_3",
    "b014_q_8_4",
    "b014_q_8_5",
    "b014_q_8_6",
    "b014_q_9_1",
    "b014_q_9_2",
    "b014_q_9_3",
    "b014_q_10_1",
    "b014_q_10_2",
    "b014_q_10_3",
    "b014_q_10_4",
    "b014_q_10_5",
    "b014_q_10_6",
)
B014_TEXT_KEYS = (
    "b014_q_2_7_ict_tools",
    "b014_q_6_8_cr_panel_names",
    "b014_q_7_7_cr_panel_names",
)
MDQMS_STATUS_OPTIONS = (
    "C: Conformity",
    "O: Observation",
    "NC: Non-Conformity",
    "MN: Major Non-Conformity",
    "NA: Not Applicable",
)
MDQMS_B001_SECTIONS = [
    {
        "serial": "1",
        "title": "B001 for Initial Only",
        "status_key": "b014_mdqms_section_1_status",
        "document_title": "B001 Company Profile Questionnaire",
        "rows": [
            ("b014_q_1_1", "1.1 Are Key Processes / Functions & Operations included in Certification Scope?"),
            ("b014_q_1_2", "1.2 Accreditation"),
            ("b014_q_1_3", "1.3 Key Technical Resources and Equipment and its relevance to the Scope"),
            ("b014_q_1_4", "1.4 Outsourced Processes details"),
            ("b014_q_1_5", "1.5 Shift wise bifurcation of timings and activities"),
            ("b014_q_1_6", "1.6 Employees and their distribution as per the activity in the scope"),
            ("b014_q_1_7", "1.7 Is any Consultant being used and details been filled?"),
            ("b014_q_1_8", "1.8 Have details of Statutory / Regulatory Requirements (legal) been mentioned?"),
            ("b014_q_1_9", "1.9 Has the client opted for Remote Audit? If Yes, specify the ICT Tools used?"),
            ("b014_q_1_10", "1.10 Is the device packed and/or sterilized externally?"),
            ("b014_q_1_11", "1.11 Has Appendix been filled adequately in case opted for Multi-site and/or Temporary Site Organization?"),
            ("b014_q_1_12", "1.12 Is device manufactured as a sterile device? If yes, which sterilization method is applied?"),
            ("b014_q_1_13", "1.13 Has client conducted Internal Audits and Management Review Meetings?"),
            ("b014_q_1_14", "1.14 Has risk profile been filled adequately and risk category identified?"),
            ("b014_q_1_15", "1.15 Legal / Statutory / Regulatory / Other requirements"),
            ("b014_q_1_16", "1.16 Is the client into importing or exporting activities? If yes, then have country regulations been mentioned?"),
            ("b014_q_1_17", "1.17 Is there any subcontract Manufacturing?"),
            ("b014_q_1_18", "1.18 Degree of Integration of the MS"),
        ],
    },
    {
        "serial": "2",
        "title": "B001-C Annual Update of Company Profile",
        "status_key": "b014_mdqms_section_2_status",
        "document_title": "B001-C Annual Update of Company Profile\n(Not Applicable in case of Initial)",
        "rows": [
            ("b014_q_2_1", "2.1 Change in the Registered Scope - Product/Scope"),
            ("b014_q_2_2", "2.2 Accreditation"),
            ("b014_q_2_3", "2.3 Change in Key Technical Resources and Equipment and its relevance to the Scope"),
            ("b014_q_2_4", "2.4 Change in No. of Employee/Shift"),
            ("b014_q_2_5", "2.5 Change in the Registered Location"),
            ("b014_q_2_6", "2.6 Any other Change"),
            ("b014_q_2_7", "2.7 Are Key Processes/Functions & Operations included in Certification Scope?"),
            ("b014_q_2_8", "2.8 Is any Consultant being used and details been filled?"),
            ("b014_q_2_9", "2.9 Has Appendix been filled adequately in case opted for Multi-site and/or Temporary Site Organization?"),
        ],
    },
    {
        "serial": "3",
        "title": "For Remote Audit Only",
        "status_key": "b014_mdqms_section_3_status",
        "document_title": "B092 Remote Audit Questionnaire",
        "rows": [
            ("b014_q_3_1", "3.1 Rows for Use of ICT properly filled?"),
            ("b014_q_3_2", "3.2 Availability of Personnel adequately mentioned?"),
            ("b014_q_3_3", "3.3 Each MS Operation fully working or not?"),
        ],
    },
    {
        "serial": "4",
        "title": "B002/B002-C Registration",
        "status_key": "b014_mdqms_section_4_status",
        "document_title": "B002/B002-C Registration",
        "rows": [
            ("b014_q_4_1", "4.1 Are B002 details identical to B001 details?"),
            ("b014_q_4_2", "4.2 Acceptance by client Authorized Signatory"),
        ],
    },
    {
        "serial": "5",
        "title": "Quotation",
        "status_key": "b014_mdqms_section_5_status",
        "document_title": "Quotation",
        "rows": [
            ("b014_q_5_1", "5.1 Is quotation duly signed by the BSCIC Sales Staff and Client?"),
        ],
    },
    {
        "serial": "6",
        "title": "Certificate Transfer Cases - if applicable",
        "status_key": "b014_mdqms_section_6_status",
        "document_title": "Certificate Transfer Cases - if applicable",
        "rows": [
            ("b014_q_6_1", "6.1 Review of the reports from the previous certification body"),
            ("b014_q_6_2", "6.2 Review of previously issued certificates"),
            ("b014_q_6_3", "6.3 Tracking the nonconformities/findings from the previous Audits Audit"),
            ("b014_q_6_4", "6.4 Are results documented in the \"Certificate of Transfer\" checklist"),
        ],
    },
    {
        "serial": "7",
        "title": "B012 Contract Review Record",
        "status_key": "b014_mdqms_section_7_status",
        "document_title": "B012 Contract Review Record",
        "rows": [
            ("b014_q_7_1", "7.1 Any change from B001/B001-C Questionnaire and other information as received from the client? For reference, Process Complexity, Outsourced Processes, No. of Employees and Shifts, etc."),
            ("b014_q_7_2", "7.2 Is the Geographic Location within the scope of accreditation?"),
            ("b014_q_7_3", "7.3 Activity Code with IAF Number/NACE Code/Technical area/Category and Business Sector"),
            ("b014_q_7_4", "7.4 Audit Team and its Balance"),
            ("b014_q_7_5", "7.5 Is the basis for Reduction/Increase in Man-days justified?"),
            ("b014_q_7_6", "7.6 Have Unskilled workers, Temporaries/Casuals/Trainees and Part Time Employees engaged in the organisation? Do their activities affect the Management Standard of the organisation?"),
            ("b014_q_7_7", "7.7 Are the Audit man-days justified as per IAF MD09?"),
            ("b014_q_7_8", "7.8 Has the application reviewed by Contract Review Panel? If yes, then the Names of persons involved in CR panel?"),
            ("b014_q_7_9", "7.9 Has Appendix A been filled in case of Temporary Sites & Multi Site Organization?"),
            ("b014_q_7_10", "7.10 Has Appendix B to B012 Audit Programme been filled for complete 3 years cycle as per applicability of the organisation?"),
            ("b014_q_7_11", "7.11 Has Appendix D to B012 Remote Audit and Onsite Validation Visit properly filled and CR panel Recommendation is adequate and justified?"),
            ("b014_q_7_12", "7.12 Result(s) of any prior audits, if conducted? Are the previous audit findings adequately closed/implemented?\nApplicable only for SA and REA audit"),
            ("b014_q_7_13", "7.13 Is there any change in Technical Area/Sub Technical Area with Code?\nApplicable only for SA and REA audit"),
            ("b014_q_7_14", "7.14 Have changes in SAP been updated based on information in B001C Form?\nApplicable only for SA and REA audit"),
            ("b014_q_7_15", "7.15 Are All shifts coverage in 3 year certification cycle?\nApplicable only for SA and REA audit"),
        ],
    },
]
MDQMS_STAGE_CHECKLIST_SECTIONS = [
    {
        "serial": "8",
        "document_title": "B019 - Stage 1 Auditor Allocation",
        "rows": [
            ("b014_mdqms_q_10_1", "8.1 Are Audit Man-days, Audit Team and Technical Area as per the B012?"),
            ("b014_mdqms_q_10_2", "8.2 Is COI Confirmed and Accepted from the Audit Team and Client?"),
            ("b014_mdqms_q_10_3", "8.3 Are all shifts covered in the Audit timings?"),
            ("b014_mdqms_q_10_4", "8.4 Are Specific Requirements filled in the form as per the Scope and Requirement?"),
            ("b014_mdqms_q_10_5", "8.5 Have the applicable Statutory / Regulatory / Technological / Other Requirements been addressed?"),
            ("b014_mdqms_q_10_6", "8.6 Have changes since last Audit intimated to auditor, if any?"),
        ],
    },
    {
        "serial": "9",
        "document_title": "B004 - Stage 1 Audit Plan",
        "rows": [
            ("b014_mdqms_q_11_1", "9.1 Have Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_11_2", "9.2 Have Client Function / Processes specific to the Scope and Management Standard of the organisation been mentioned?"),
            ("b014_mdqms_q_11_3", "9.3 Have all shifts and sites, including temporary or multi-site selection, been covered?"),
            ("b014_mdqms_q_11_4", "9.4 Is time appropriately bifurcated for every Function / Processes and sites as per the criticality?"),
            ("b014_mdqms_q_11_5", "9.5 Are Client Function / Processes scheduled for Audit as per SAP?"),
        ],
    },
    {
        "serial": "10",
        "document_title": "Stage 1 - PRA Progress Review Audit Report",
        "rows": [
            ("b014_mdqms_q_12_1", "10.1 Has Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_12_2", "10.2 Are all MD-QMS documented information references covered?"),
            ("b014_mdqms_q_12_3", "10.3 Are Medical Device Files maintained?"),
            ("b014_mdqms_q_12_4", "10.4 Are Objective Evidence and Findings References adequately covered to proceed for Stage 2 Audit?"),
            ("b014_mdqms_q_12_5", "10.5 Have the applicable Statutory / Regulatory / Technological / Other Requirements been addressed?"),
            ("b014_mdqms_q_12_6", "10.6 Evaluation of Internal Audit"),
            ("b014_mdqms_q_12_7", "10.7 Evaluation of MRM"),
            ("b014_mdqms_q_12_8", "10.8 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_mdqms_q_12_9", "10.9 Number of AOC raised"),
            ("b014_mdqms_q_12_10", "10.10 Has Auditor made recommendation for conduct of Registration Audit?"),
            ("b014_mdqms_q_12_11", "10.11 Has Supplementary PR Audit been filled in case of Major nature of AOC?"),
            ("b014_mdqms_q_12_12", "10.12 Has the Auditor made Declaration of Non-Conflict of Interest?"),
        ],
    },
    {
        "serial": "11",
        "document_title": "CAP from Client",
        "rows": [
            ("b014_mdqms_q_13_1", "11.1 Is Corrective Action appropriate?"),
            ("b014_mdqms_q_13_2", "11.2 Does any AOC response in CAP indicate non-achievement of objectives?"),
            ("b014_mdqms_q_13_3", "11.3 Is timeline of closing the CAP achieved?"),
        ],
    },
    {
        "serial": "13",
        "document_title": "B019 - Auditor Allocation - Stage 2 / SA / REA",
        "rows": [
            ("b014_mdqms_q_15_1", "13.1 Are Audit Man-days, Audit Team and Technical Area as per the B012?"),
            ("b014_mdqms_q_15_2", "13.2 Is COI Confirmed and Accepted from the Audit Team and Client?"),
            ("b014_mdqms_q_15_3", "13.3 Are all shifts covered in the Audit timings?"),
            ("b014_mdqms_q_15_4", "13.4 Are Specific Requirements filled in the form as per the Scope and Requirement?"),
            ("b014_mdqms_q_15_5", "13.5 Have changes since last Audit intimated to Auditor, if any?"),
            ("b014_mdqms_q_15_6", "13.6 Have last Audit's Findings been sent to auditor?"),
            ("b014_mdqms_q_15_7", "13.7 Are any non-covered shifts / operations in previous audit included into present Surveillance Audit?"),
        ],
    },
    {
        "serial": "14",
        "document_title": "B004 - Audit Plan - Stage 2 / SA / REA",
        "rows": [
            ("b014_mdqms_q_16_1", "14.1 Have Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_16_2", "14.2 Have the Audit included verification of previous findings, if any?"),
            ("b014_mdqms_q_16_3", "14.3 Are Technical Areas performed by the Code Holder?"),
            ("b014_mdqms_q_16_4", "14.4 Have all shifts and sites, including temporary or multi-site, been covered?"),
            ("b014_mdqms_q_16_5", "14.5 Is time appropriately bifurcated for every Function / Processes and sites as per the criticality?"),
            ("b014_mdqms_q_16_6", "14.6 Are Client Function / Processes scheduled for Audit as per SAP?"),
        ],
    },
    {
        "serial": "15",
        "document_title": "B030 - Audit Report - Stage 2 / SA / REA",
        "rows": [
            ("b014_mdqms_q_17_1", "15.1 Is Opening Closing Meeting Checklist ticked?"),
            ("b014_mdqms_q_17_2", "15.2 MDQMS Documented Information"),
            ("b014_mdqms_q_17_3", "15.3 Work Environment & Contamination Control"),
            ("b014_mdqms_q_17_4", "15.4 Verification and validation of the medical device"),
            ("b014_mdqms_q_17_5", "15.5 Labelling, Identification & Traceability Requirements related to the Product"),
            ("b014_mdqms_q_17_6", "15.6 Reporting to regulatory authorities"),
            ("b014_mdqms_q_17_7", "15.7 Has the Auditor add commentary of sterilization and its method?"),
            ("b014_mdqms_q_17_8", "15.8 Risks Associated with the Medical Device"),
            ("b014_mdqms_q_17_9", "15.9 Outsourced Processes detail"),
            ("b014_mdqms_q_17_10", "15.10 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_mdqms_q_17_11", "15.11 Other Shifts Verification"),
            ("b014_mdqms_q_17_12", "15.12 Temporary Site Details, such as installation-site details"),
            ("b014_mdqms_q_17_13", "15.13 Other locations/sites' objective evidence"),
            ("b014_mdqms_q_17_14", "15.14 Visibility of closure evidence of Finding(s) raised during last visit"),
            ("b014_mdqms_q_17_15", "15.15 Do the Details of Finding(s) support the Management Standard Reference Clause against which it is given?"),
            ("b014_mdqms_q_17_16", "15.16 Does any Finding(s) look Major where it is not reported as Major?"),
            ("b014_mdqms_q_17_17", "15.17 Has Auditor made recommendation for Certification/Continuation?"),
            ("b014_mdqms_q_17_18", "15.18 Has Supplementary Audit been filled in case of Major NCR?"),
            ("b014_mdqms_q_17_19", "15.19 Are Client Function/Processes scheduled for Audit for the next Surveillance cycle in SAP?"),
            ("b014_mdqms_q_17_20", "15.20 Has SA Audit been done within one year? If No, then has the Suspension Notice been sent to the client? For SA only."),
            ("b014_mdqms_q_17_21", "15.21 Process Approach & PDCA followed"),
            ("b014_mdqms_q_17_22", "15.22 Are evidence collected tangible/satisfactory as per the scope?"),
            ("b014_mdqms_q_17_23", "15.23 Has REA Sheet been filled appropriately?"),
            ("b014_mdqms_q_17_24", "15.24 Has REA Audit been done well in time? If not, then has withdrawal notice been sent in time?"),
        ],
    },
    {
        "serial": "16",
        "document_title": "CAP from Client",
        "rows": [
            ("b014_mdqms_q_18_1", "16.1 Is Root Cause properly addressed?"),
            ("b014_mdqms_q_18_2", "16.2 Is Correction adequate?"),
            ("b014_mdqms_q_18_3", "16.3 Is Corrective Action appropriate?"),
            ("b014_mdqms_q_18_4", "16.4 Does any NCR response in CAP indicate non-achievement of objectives?"),
            ("b014_mdqms_q_18_5", "16.5 Is correction proposed acceptable by the auditor? If yes, is the evidence of correction referred? If no, is the reason for rejection specified?"),
            ("b014_mdqms_q_18_6", "16.6 Is Corrective Action proposed acceptable to auditor? If yes, is the evidence referred or verification left pending for next audit by the auditor? If no, is the reason for rejection specified?"),
            ("b014_mdqms_q_18_7", "16.7 Is timeline of closing the CAP achieved?"),
        ],
    },
    {
        "serial": "17",
        "document_title": "Scope",
        "rows": [
            ("b014_mdqms_q_19_1", "17.1 Is the Scope recommended by Auditor being recommended for Certification/Continuation by the CDR panel?"),
        ],
    },
]
MDQMS_SPA_CHECKLIST_SECTIONS = [
    {
        "serial": "1",
        "document_title": "Additional Questionnaire",
        "rows": [
            ("b014_mdqms_spa_q_1_1", "1.1 MD-QMS Team and details"),
            ("b014_mdqms_spa_q_1_2", "1.2 Is your device manufactured as a sterile device? If yes, which sterilization method is applied and Number of employees in sterilization process."),
            ("b014_mdqms_spa_q_1_3", "1.3 Is the device packed and/or sterilized externally?"),
            ("b014_mdqms_spa_q_1_4", "1.4 Is the client into importing or exporting activities? If yes, then have country regulations been mentioned?"),
            ("b014_mdqms_spa_q_1_5", "1.5 Has client conducted Internal Audits and Management Review Meetings?"),
            ("b014_mdqms_spa_q_1_6", "1.6 Has risk profile been filled adequately and risk category identified?"),
        ],
    },
    {
        "serial": "2",
        "document_title": "SPA\nSupplementary Assessment Report",
        "rows": [
            ("b014_mdqms_spa_q_2_1", "2.1 Is Opening Closing Meeting Checklist ticked"),
            ("b014_mdqms_spa_q_2_2", "2.2 MDQMS Documented Information"),
            ("b014_mdqms_spa_q_2_3", "2.3 Work Environment & Contamination Control"),
            ("b014_mdqms_spa_q_2_4", "2.4 Verification and validation of the medical device:"),
            ("b014_mdqms_spa_q_2_5", "2.5 Labelling, Identification & Traceability Requirements related to the Product"),
            ("b014_mdqms_spa_q_2_6", "2.6 Reporting to regulatory authorities"),
            ("b014_mdqms_spa_q_2_7", "2.7 Evaluation of Internal Audit"),
            ("b014_mdqms_spa_q_2_8", "2.8 Evaluation of MRM"),
            ("b014_mdqms_spa_q_2_9", "2.9 Risks Associated with the Medical Device"),
            ("b014_mdqms_spa_q_2_10", "2.10 Outsourced Processes detail"),
            ("b014_mdqms_spa_q_2_11", "2.11 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_mdqms_spa_q_2_12", "2.12 Categorization & Number of audit findings (Major/Minor/OBS/OFI)"),
            ("b014_mdqms_spa_q_2_13", "2.13 Other Shifts Verification"),
            ("b014_mdqms_spa_q_2_14", "2.14 Temporary Site Details"),
            ("b014_mdqms_spa_q_2_15", "2.15 Other locations/sites' objective evidences"),
            ("b014_mdqms_spa_q_2_16", "2.16 Visibility of Closure evidences of NCs / Observations / OFIs raised during last visit in Logo/Marks/CAP/CAT Sheet"),
            ("b014_mdqms_spa_q_2_17", "2.17 Do the Details of nonconformity support Management Standard Reference Clause against which it is given?"),
            ("b014_mdqms_spa_q_2_18", "2.18 Does any NCR looks Major where it is not reported as Major?"),
            ("b014_mdqms_spa_q_2_19", "2.19 Has auditor made recommendation for Certification?"),
            ("b014_mdqms_spa_q_2_20", "2.20 Are Client Function / Processes scheduled for assessment for the next Surveillance cycles in SAP?"),
            ("b014_mdqms_spa_q_2_21", "2.21 Process Approach & PDCA followed"),
            ("b014_mdqms_spa_q_2_22", "2.22 Are evidences collected tangible/satisfactory as per the scope?"),
        ],
    },
    {
        "serial": "3",
        "document_title": "CAP from client",
        "rows": [
            ("b014_mdqms_spa_q_3_1", "3.1 Is Root Cause properly addressed?"),
            ("b014_mdqms_spa_q_3_2", "3.2 Is Correction adequate?"),
            ("b014_mdqms_spa_q_3_3", "3.3 Is Corrective Action appropriate?"),
            ("b014_mdqms_spa_q_3_4", "3.4 Does any NCR response in CAP indicates non-achievement of objectives?"),
            ("b014_mdqms_spa_q_3_5", "3.5 Is timeline of closing the CAP achieved?"),
        ],
    },
    {
        "serial": "4",
        "document_title": "Scope",
        "rows": [
            ("b014_mdqms_spa_q_4_1", "Scope being recommended for Certification"),
        ],
    },
    {
        "serial": "5",
        "document_title": "Additional Comments/Notes",
        "rows": [
            ("b014_mdqms_spa_q_5_1", "Additional Comments/Notes"),
        ],
    },
]
MDQMS_B001_COMMENT_KEYS = tuple(
    key
    for section in MDQMS_B001_SECTIONS
    for key, _requirement in section["rows"]
)
MDQMS_STAGE_COMMENT_KEYS = tuple(
    key
    for section in MDQMS_STAGE_CHECKLIST_SECTIONS
    for key, _requirement in section["rows"]
)
MDQMS_SPA_COMMENT_KEYS = tuple(
    key
    for section in MDQMS_SPA_CHECKLIST_SECTIONS
    for key, _requirement in section["rows"]
)
MDQMS_B001_STATUS_KEYS = tuple(f"{key}_status" for key in MDQMS_B001_COMMENT_KEYS)
MDQMS_STAGE_STATUS_KEYS = tuple(f"{key}_status" for key in MDQMS_STAGE_COMMENT_KEYS)
MDQMS_SPA_STATUS_KEYS = tuple(f"{key}_status" for key in MDQMS_SPA_COMMENT_KEYS)
MDQMS_B001_SECTION_STATUS_KEYS = tuple(section["status_key"] for section in MDQMS_B001_SECTIONS)
MDQMS_APPROVAL_KEYS = (
    "b014_mdqms_section_14_accreditation_manager_name",
    "b014_mdqms_section_14_accreditation_manager_signature",
    "b014_mdqms_section_14_accreditation_manager_date",
    "b014_mdqms_section_14_scheme_lead_auditor_name",
    "b014_mdqms_section_14_scheme_lead_auditor_signature",
    "b014_mdqms_section_14_scheme_lead_auditor_date",
)
MDQMS_CERTIFICATION_DECISIONS = [
    ("decision_1", "1. ISSUE CERTIFICATE (No CAR B021 required)"),
    ("decision_2", "2. ISSUE CERTIFICATE (subject to B021 CAR & should be replied in one month)"),
    ("decision_3", "3. HOLD CERTIFICATION DECISION unless CAR B021 is closed with correction & Review again"),
    ("decision_4", "4. Re-affirmation Case (CDR Panellist Re-affirmation)"),
]
FOOD_B014_REA_CERTIFICATION_DECISIONS = [
    ("decision_1", "1. ACCEPT Recommendations AND ISSUE CERTIFICATE FOR NEXT 3 YEARS (No CAR B021 required)"),
    ("decision_2", "2. ACCEPT Recommendations (subject to B021 CAR & should be replied in one month) AND ISSUE CERTIFICATE FOR NEXT 3 YEARS"),
    ("decision_3", "3. HOLD Recommendations unless CAR B021 is closed with correction & Review again"),
    ("decision_4", "4. Re-affirmation Case (CDR Panellist Re-affirmation)"),
]
MDQMS_CERTIFICATION_DECISION_KEYS = ["b014_mdqms_certification_decision"]
for decision_key, _decision_title in MDQMS_CERTIFICATION_DECISIONS:
    for role_key in ("accreditation_manager", "scheme_lead_auditor"):
        for field_key in ("name", "signature", "date"):
            MDQMS_CERTIFICATION_DECISION_KEYS.append(
                f"b014_mdqms_certification_{decision_key}_{role_key}_{field_key}"
            )
MDQMS_CERTIFICATION_DECISION_KEYS.extend([
    "b014_mdqms_certification_decision_4_reaffirmation_reason",
    "b014_mdqms_certification_decision_4_cap_verification_pending",
    "b014_mdqms_certification_decision_4_payment_delay",
    "b014_mdqms_certification_decision_4_final_date",
])
MDQMS_CERTIFICATION_DECISION_KEYS = tuple(MDQMS_CERTIFICATION_DECISION_KEYS)
FOOD_B014_Q_1_7_TEXT = (
    "1.7 Details of Head Office (If Applicable) and No. of Temporary Sites, "
    "Multi Sites or offsites (if any) with required Details"
)
FOOD_B014_B001_SECTION_1_ROWS = [
    ("b014_q_1_1", "1.1 Are Key Processes / Functions & Operations included in Certification Scope?"),
    ("b014_q_1_2", "1.2 Accreditation"),
    ("b014_q_1_3", "1.3 Key Technical Resources and Equipment and its relevance to the Scope"),
    ("b014_q_1_4", "1.4 Outsourced Processes details"),
    ("b014_q_1_5", "1.5 Shift wise bifurcation of timings and activities"),
    ("b014_q_1_6", "1.6 Employees and their distribution as per the activity in the scope"),
    ("b014_q_1_7", FOOD_B014_Q_1_7_TEXT),
    ("b014_q_1_8", "1.8 Is any Consultant being used and details been filled?"),
    ("b014_q_1_9", "1.9 Have details of Statutory/ Regulatory Requirements (legal) been mentioned?"),
    ("b014_q_1_10", "1.10 Has the client opted for Remote Audit? If Yes, specify the ICT Tools used?"),
    ("b014_q_1_11", "1.11 Has Appendix been filled adequately in case opted for Multi-site Organization?"),
    ("b014_q_1_12", "1.12 Degree of Integration of the MS"),
    ("b014_q_1_13", "1.13 Have details of black out days filled"),
]
FOOD_B014_B001_SECTION_OVERRIDES = {
    "1": {
        "title": "B001 for Initial Only",
        "document_title": "B001 Company Profile Questionnaire",
        "rows": FOOD_B014_B001_SECTION_1_ROWS,
    },
    "2": {
        "title": "B059 Additional Questionnaire",
        "document_title": "B059\nAdditional Questionnaire",
        "rows": [
            ("b014_q_2_1", "2.1 FSTL Team and details"),
            ("b014_q_2_2", "2.2 Have CCPs and their Critical limits been mentioned?"),
            ("b014_q_2_3", "2.3 Has Validation and Verification activities been mentioned?"),
            ("b014_q_2_4", "2.4 Is the client into importing or exporting activities? If yes, then have country regulations been mentioned?"),
            ("b014_q_2_5", "2.5 Has risk profile been filled adequately and risk category identified?"),
            ("b014_q_2_6", "2.6 Are table filled for FSSC (If Applicable)"),
        ],
    },
    "3": {
        "title": "B092 Remote Audit Questionnaire",
        "document_title": "B092\nRemote Audit Questionnaire",
        "rows": [
            ("b014_q_3_1", "3.1 Rows for Use of ICT properly filled?"),
            ("b014_q_3_2", "3.2 Availability of Personnel adequately mentioned?"),
            ("b014_q_3_3", "3.3 Each MS Operation fully working or not?"),
        ],
    },
    "4": {
        "title": "B002 Registration Application",
        "document_title": "B002\nRegistration Application",
        "rows": [
            ("b014_q_4_1", "4.1 Are B002 details identical to B001 details?"),
            ("b014_q_4_2", "4.2 Acceptance by client Authorized Signatory"),
        ],
    },
    "5": {
        "title": "Quotation",
        "document_title": "Quotation",
        "rows": [
            ("b014_q_5_1", "5.1 Is quotation duly signed by the BSCIC Sales Staff and Client?"),
        ],
    },
    "6": {
        "title": "Certificate transfer Cases - if applicable",
        "document_title": "Certificate transfer\nCases - if applicable",
        "rows": [
            ("b014_q_6_1", "6.1 Review of the reports from the previous certification body"),
            ("b014_q_6_2", "6.2 Review of previously issued certificates"),
            ("b014_q_6_3", "6.3 Tracking the nonconformities / findings from the previous audits audit"),
            ("b014_q_6_4", "6.4 Are results documented in the \"Certificate of Transfer\" checklist"),
        ],
    },
    "7": {
        "title": "B012 Contract Review Record",
        "document_title": "B012\nContract Review Record",
        "rows": [
            ("b014_q_7_1", "7.1 Any change from B001 Questionary and other information as received from the client? For reference, Process Complexity, Outsourced Processes, No. of Employees and Shifts, etc."),
            ("b014_q_7_2", "7.2 Is the Geographic Location within the scope of accreditation?"),
            ("b014_q_7_3", "7.3 Activity Code with Category/Sub Category/Sub-sub Category Code and Business Sector"),
            ("b014_q_7_4", "7.4 Audit Team and its Balance"),
            ("b014_q_7_5", "7.5 Is the basis for Reduction/Increase in Man-days justified?"),
            ("b014_q_7_6", "7.6 Were Unskilled workers, Temporaries/Casuals/Trainees and Part Time Employees engaged in the organisation? Do their activities affect the Management Standard of the organisation?"),
            ("b014_q_7_7", "7.7 Are the Audit man-days justified as per requirement of MS standard guidelines?"),
            ("b014_q_7_8", "7.8 Has the application reviewed by Contract Review Panel. If yes, then the Names of persons involved in CR panel?"),
            ("b014_q_7_9", "7.9 Has Appendix A been filled in case of Head office/Off-site/ Temporary Sites & Multi Site Organization?"),
            ("b014_q_7_10", "7.10 Has Appendix B to B012 Audit Programme been filled for complete 3 years cycle as per applicability of the organisation?"),
            ("b014_q_7_11", "7.11 Has Appendix D to B012 Remote audit and Onsite Validation Visit properly filled and CR panel Recommendation is adequate and justified?"),
        ],
    },
}
FOOD_B014_REA_B001_SECTIONS = [
    {
        "serial": "1",
        "title": "Any Change in B001-C Annual Update of Company Profile",
        "status_key": "b014_mdqms_section_2_status",
        "document_title": "Any Change in B001-C\nAnnual Update of\nCompany Profile",
        "rows": [
            ("b014_q_2_1", "1.1 Change in the Registered Scope - Product/Scope Extension/Accreditation"),
            ("b014_q_2_2", "1.2 Accreditation"),
            ("b014_q_2_3", "1.3 Change in Key Technical Resources and Equipment and its relevance to the Scope"),
            ("b014_q_2_4", "1.4 Outsourced Processes details"),
            ("b014_q_2_5", "1.5 Change in No. of Employee/ Shift"),
            ("b014_q_2_6", "1.6 Change in the Registered Location"),
            ("b014_q_2_7", "1.7 Any other Change"),
            ("b014_q_2_8", "1.8 Are Key Processes/ Functions & Operations included in Certification Scope?"),
        ],
    },
    {
        "serial": "2",
        "title": "B059 Additional Questionnaire",
        "status_key": "b014_mdqms_section_1_status",
        "document_title": "B059\nAdditional\nQuestionnaire",
        "rows": [
            ("b014_q_1_1", "2.1 FSTL Team and details"),
            ("b014_q_1_2", "2.2 Any new HACCP Plan included? Have CCPs and their Critical limits been mentioned for the same?"),
            ("b014_q_1_3", "2.3 If 2.2 is yes, then has Validation and Verification activities been carried out for this HACCP Plan?"),
            ("b014_q_1_4", "2.4 Has the client started importing or exporting of any RM/FG? If yes, then have country regulations been mentioned?"),
            ("b014_q_1_5", "2.5 If yes for new product(s) addition, then has risk profile been filled adequately and risk category re-assessed?"),
            ("b014_q_1_6", "2.6 Are applicable requirements filled for FSSC (If Applicable)"),
        ],
    },
    {
        "serial": "3",
        "title": "B092 Remote Audit Questionnaire",
        "status_key": "b014_mdqms_section_3_status",
        "document_title": "B092\nRemote Audit\nQuestionnaire",
        "rows": [
            ("b014_q_3_1", "3.1 Rows for Use of ICT properly filled?"),
            ("b014_q_3_2", "3.2 Availability of Personnel adequately mentioned?"),
            ("b014_q_3_3", "3.3 Each MS Operation fully working or not?"),
        ],
    },
    {
        "serial": "4",
        "title": "Advance Notice",
        "status_key": "b014_food_rea_section_4_status",
        "document_title": "Advance Notice",
        "rows": [
            ("b014_q_7_advance_notice", "4 Is prior intimation in the form of Advance Notice sent to the client?"),
        ],
    },
    {
        "serial": "5",
        "title": "Certificate transfer Cases - if applicable",
        "status_key": "b014_food_rea_section_5_status",
        "document_title": "Certificate transfer\nCases - if applicable",
        "rows": [
            ("b014_q_5_1", "5.1 Review of the reports from the previous certification body"),
            ("b014_q_5_2", "5.2 Review of previously issued certificates"),
            ("b014_q_5_3", "5.3 Tracking the nonconformities / findings from the previous audits audit"),
            ("b014_q_5_4", "5.4 Are results documented in the \"Certificate of Transfer\" checklist"),
        ],
    },
    {
        "serial": "6",
        "title": "Post Contract Review Record",
        "status_key": "b014_food_rea_section_6_status",
        "document_title": "Post Contract Review\nRecord",
        "rows": [
            ("b014_q_7_1", "6.1 Changes from B001-C, B059 and other information as received from the client highlighted and considered?"),
            ("b014_q_7_2", "6.2 Is a Stage 1 necessary for recertification processes?"),
            ("b014_q_7_3", "6.3 Result(s) of any prior audits (if conducted)\nAre the previous audit findings adequately closed"),
            ("b014_q_7_4", "6.4 Is there any change in Technical Area/Sub Technical Area with Code?"),
            ("b014_q_7_5", "6.5 audit Team and its Balance"),
            ("b014_q_7_6", "6.6 Is the basis for Reduction/Increase in Man-days justified?"),
            ("b014_q_7_7", "6.7 Have any new Unskilled workers, Temporaries/Casuals/Trainees and Part Time Employees joined in the organisation? Do their activities affect the Environmental Management System of the organisation?"),
            ("b014_q_7_8", "6.8 Any new applicable Statutory / Regulatory / Other Requirements been identified and adopted as against previous declaration?"),
            ("b014_q_7_9", "6.9 Are the Audit man-days justified as per ISO 22003-1:2022?"),
            ("b014_q_7_10", "6.10 Has the application reviewed by Contract Review Panel. If yes, then the Names of persons involved in CR panel?"),
            ("b014_q_7_11", "6.11 Has Appendix A been filled in case of Temporary Sites & Multi Site Organization?"),
            ("b014_q_7_12", "6.12 Has Appendix B to B012 Audit Programme been filled for complete 3 years cycle as per applicability of the organisation?"),
            ("b014_q_7_13", "6.13 Have changes in SAP been updated based on information in B001 C Form?"),
            ("b014_q_7_14", "6.14 Are All shifts coverage in 3 year certification cycle?"),
        ],
    },
    {
        "serial": "7",
        "title": "REA B019 Allocation",
        "status_key": "b014_food_rea_section_7_status",
        "document_title": "REA B019 Allocation",
        "rows": [
            ("b014_food_rea_q_7_1", "7.1 Have last year's NCs sent to auditor?"),
            ("b014_food_rea_q_7_2", "7.2 Have the applicable Statutory / Regulatory / Technological / Other Requirements been addressed?"),
            ("b014_food_rea_q_7_3", "7.3 SAP Availability"),
            ("b014_food_rea_q_7_4", "7.4 Have changes since last audit intimated to auditor, if any?"),
            ("b014_food_rea_q_7_5", "7.5 Are audit Man-days, audit Team and Category Code as per the B012?"),
            ("b014_food_rea_q_7_6", "7.6 Is COI Confirmed and Accepted from the audit Team and Client?"),
            ("b014_food_rea_q_7_7", "7.7 Are all shifts covered in the audit timings?"),
            ("b014_food_rea_q_7_8", "7.8 Are Specific Requirements filled in the form as per the Scope and Requirement?"),
        ],
    },
    {
        "serial": "8",
        "title": "REA B004 audit Schedule",
        "status_key": "b014_food_rea_section_8_status",
        "document_title": "REA B004 audit\nSchedule",
        "rows": [
            ("b014_food_rea_q_8_1", "8.1 Have Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_food_rea_q_8_2", "8.2 Have Client Function/ Processes specific to the Scope of the organisation been mentioned?"),
            ("b014_food_rea_q_8_3", "8.3 Are Technical Areas being performed by the Code Holder?"),
            ("b014_food_rea_q_8_4", "8.4 Have all shifts and sites (temporary or multi-site) been covered?"),
            ("b014_food_rea_q_8_5", "8.5 Adequate timing for plant / facilities verification, legal compliances and document review"),
            ("b014_food_rea_q_8_6", "8.6 Are Client Function/ Processes scheduled for audit as per SAP?"),
            ("b014_food_rea_q_8_7", "8.7 In case a Stage 1 was required, does the schedule address as per points of Stage 1?"),
        ],
    },
    {
        "serial": "9",
        "title": "Re-audit Report",
        "status_key": "b014_food_rea_section_9_status",
        "document_title": "Re-audit Report",
        "rows": [
            ("b014_food_rea_q_9_1", "9.1 Is Opening Closing Meeting PPT filled Properly"),
            ("b014_food_rea_q_9_2", "9.2 Documented Information & Changes"),
            ("b014_food_rea_q_9_3", "9.3 Have No. of Product lines been verified?"),
            ("b014_food_rea_q_9_4", "9.4 Have No. of HACCP Studies been verified?"),
            ("b014_food_rea_q_9_5", "9.5 Have CCPs & their Critical Limits been verified?"),
            ("b014_food_rea_q_9_6", "9.6 Have PRPs & OPRPs been addressed?"),
            ("b014_food_rea_q_9_7", "9.7 Control Measures"),
            ("b014_food_rea_q_9_8", "9.8 Internal Audit and MRM"),
            ("b014_food_rea_q_9_9", "9.9 Traceability requirements & Mock Recall"),
            ("b014_food_rea_q_9_10", "9.10 Temperature Indicating/Recording equipment"),
            ("b014_food_rea_q_9_11", "9.11 Verification & Validation (for new, if applicable and existing products added)"),
            ("b014_food_rea_q_9_12", "9.12 Laboratory name and Test Results - Equipments, Food contact surfaces, Hand Swabs, Packaging materials migration, Food product"),
            ("b014_food_rea_q_9_13", "9.13 Is the out-sourced laboratory for above results approved from appropriate Accreditation Body? For reference, NABL / FSSAI, EIAC, EIC (If being exported) etc."),
            ("b014_food_rea_q_9_14", "9.14 Hygiene Practices and Food Safety Policies (Visitors', No Jewellery, etc.)"),
            ("b014_food_rea_q_9_15", "9.15 Exporting country names and regulations"),
            ("b014_food_rea_q_9_16", "9.16 Outsourced Processes details"),
            ("b014_food_rea_q_9_17", "9.17 If applicable, have findings of Stage 1 been included?"),
            ("b014_food_rea_q_9_18", "9.18 Specific Production Technologies"),
            ("b014_food_rea_q_9_19", "9.19 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_food_rea_q_9_20", "9.20 Categorization & Number of audit findings (Major/Minor/OBS/OFI)"),
            ("b014_food_rea_q_9_21", "9.21 Other Shifts Verification"),
            ("b014_food_rea_q_9_22", "9.22 Temporary Site Details"),
            ("b014_food_rea_q_9_23", "9.23 Other locations/sites' objective evidences"),
            ("b014_food_rea_q_9_24", "9.24 Visibility of Closure evidences of NCs / Observations / OFIs raised during last visit in Logo/Marks/CAP/CAT Sheet"),
            ("b014_food_rea_q_9_25", "9.25 Do the Details of nonconformity support Management Standard Reference Clause against which it is given?"),
            ("b014_food_rea_q_9_26", "9.26 Does any NCR looks Major where it is not reported as Major?"),
            ("b014_food_rea_q_9_27", "9.27 Has auditor made recommendation for Re-Certification?"),
            ("b014_food_rea_q_9_28", "9.28 Has Supplementary PR audit been filled in case of Major NCR?"),
            ("b014_food_rea_q_9_29", "9.29 Are Client Function/ Processes scheduled for audit for the next Surveillance cycles in SAP?"),
            ("b014_food_rea_q_9_30", "9.30 Process Approach & PDCA followed"),
            ("b014_food_rea_q_9_31", "9.31 Are evidences collected tangible/satisfactory as per the scope?"),
            ("b014_food_rea_q_9_32", "9.32 Has REA Audit been done within one year"),
            ("b014_food_rea_q_9_33", "9.33 Has REA Sheet been filled appropriately"),
            ("b014_food_rea_q_9_34", "9.34 In case of Remote audit Effectiveness of ICT tool mentioned?"),
            ("b014_food_rea_q_9_35", "9.35 Mention the Revised Audit Report Number?"),
            ("b014_food_rea_q_9_36", "9.36 Are their any changes from previous audit regarding change of address, scope or Legal Status?"),
        ],
    },
    {
        "serial": "10",
        "title": "Additional FSSC 22000 V6 requirements (If Applicable)",
        "status_key": "b014_food_rea_section_10_status",
        "document_title": "Additional FSSC 22000\nV6 requirements (If\nApplicable)",
        "rows": [
            ("b014_food_rea_q_10_1", "10.1 Has Head office details, audit details, scope, Audit plan deviation and audit team details are adequately filled in head office audit report (if applicable)"),
            ("b014_food_rea_q_10_2", "10.2 Does summary for FSMS Functions controlled by head office, Executive summary & Summary of audit findings and Non-conformity table is filled properly in head office audit report (if applicable)"),
            ("b014_food_rea_q_10_3", "10.3 Does Organization and Audit details with previous audit details are filled in the report"),
            ("b014_food_rea_q_10_4", "10.4 Are audit results are adequately filled in the report"),
            ("b014_food_rea_q_10_5", "10.5 Does audit duration table details adequate"),
            ("b014_food_rea_q_10_6", "10.6 Does FSSC additional requirement adequately filled and summary given is adequate"),
            ("b014_food_rea_q_10_7", "10.7 Are there satisfactory commentary given for the relevant ISO 22000 Clauses in the report"),
            ("b014_food_rea_q_10_8", "10.8 Has relevant PRP standard table is filled adequately"),
            ("b014_food_rea_q_10_9", "10.9 Does NC raised in the above are adequate to the Clauses it is given"),
            ("b014_food_rea_q_10_10", "10.10 Has any clause given reflected as Non Applicable than justification is provided"),
            ("b014_food_rea_q_10_11", "10.11 Has requirements of interpretation articles are adequately covered"),
        ],
    },
    {
        "serial": "11",
        "title": "CAP from client",
        "status_key": "b014_food_rea_section_11_status",
        "document_title": "CAP from client",
        "rows": [
            ("b014_food_rea_q_11_1", "11.1 Is Root Cause properly addressed?"),
            ("b014_food_rea_q_11_2", "11.2 Is Correction adequate?"),
            ("b014_food_rea_q_11_3", "11.3 Is Corrective Action appropriate?"),
            ("b014_food_rea_q_11_4", "11.4 Does any NCR response in CAP indicates non-achievement of objectives?"),
            ("b014_food_rea_q_11_5", "11.5 Is timeline of closing the CAP achieved?"),
        ],
    },
    {
        "serial": "12",
        "title": "Scope",
        "status_key": "b014_food_rea_section_12_status",
        "document_title": "Scope",
        "rows": [
            ("b014_food_rea_q_12_1", "Scope being recommended for Certification"),
        ],
    },
    {
        "serial": "13",
        "title": "Additional Comments/Notes",
        "status_key": "b014_food_rea_section_13_status",
        "document_title": "Additional Comments/Notes",
        "rows": [
            ("b014_food_rea_q_13_1", "Additional Comments/Notes"),
        ],
    },
]


def _copy_food_rea_sections_for_sa():
    sections = []
    for section in FOOD_B014_REA_B001_SECTIONS:
        section_copy = {
            **section,
            "title": str(section["title"]).replace("REA", "SA"),
            "status_key": str(section["status_key"]).replace("b014_food_rea_", "b014_food_sa_"),
            "document_title": str(section["document_title"]).replace("REA", "SA"),
            "rows": [
                (
                    key.replace("b014_food_rea_q_", "b014_food_sa_q_"),
                    str(requirement).replace("REA", "SA"),
                )
                for key, requirement in section["rows"]
            ],
        }
        sections.append(section_copy)
    return sections


FOOD_B014_SA_B001_SECTIONS = _copy_food_rea_sections_for_sa()
MDQMS_B001_SECTION_STATUS_KEYS = tuple(dict.fromkeys((
    *MDQMS_B001_SECTION_STATUS_KEYS,
    *(section["status_key"] for section in FOOD_B014_REA_B001_SECTIONS),
    *(section["status_key"] for section in FOOD_B014_SA_B001_SECTIONS),
)))
FOOD_B014_STAGE_CHECKLIST_OVERRIDES = {
    "8": {
        "document_title": "B019-Stage 1 Auditor Allocation",
        "rows": [
            ("b014_mdqms_q_10_1", "8.1 Are audit Man-days, audit Team and Technical Area/Category/Sub-category/Sub-sub category code is as per the B012?"),
            ("b014_mdqms_q_10_2", "8.2 Is COI Confirmed and Accepted from the audit Team and Client?"),
            ("b014_mdqms_q_10_3", "8.3 Are all shifts covered in the audit Timings?"),
            ("b014_mdqms_q_10_4", "8.4 Are Specific Requirements filled in the form as per the Scope and Requirement?"),
            ("b014_mdqms_q_10_5", "8.5 Have the applicable Statutory / Regulatory / Technological / Other Requirements been addressed?"),
        ],
    },
    "9": {
        "document_title": "B004 - Stage 1 Audit Plan",
        "rows": [
            ("b014_mdqms_q_11_1", "9.1 Have Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_11_2", "9.2 Have Client Function/ Processes specific to the Scope and Management Standard of the organisation been mentioned?"),
            ("b014_mdqms_q_11_3", "9.3 Have all shifts and sites (temporary or multi-site selection) been covered?"),
            ("b014_mdqms_q_11_4", "9.4 Is time appropriately bifurcated for every Function/ Processes and sites as per the criticality?"),
            ("b014_mdqms_q_11_5", "9.5 Are Client Function/ Processes scheduled for audit as per SAP?"),
            ("b014_mdqms_q_11_6", "9.6 Are audit mandays are bifurcated as per standard guidelines?"),
        ],
    },
    "10": {
        "document_title": "Stage 1 - PRA\nProgress Review\naudit Report",
        "rows": [
            ("b014_mdqms_q_12_1", "10.1 Has Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_12_2", "10.2 Are all FSMS Food Safety documented Information References covered"),
            ("b014_mdqms_q_12_3", "10.3 Are Objective Evidence and Findings Reference adequately covered to proceed for Stage 2 audit?"),
            ("b014_mdqms_q_12_4", "10.4 Have the applicable Statutory /Regulatory / Technological /Other Requirements been addressed?"),
            ("b014_mdqms_q_12_5", "10.5 Has No. of Product lines verified?"),
            ("b014_mdqms_q_12_6", "10.6 Has No. of HACCP Studies verified?"),
            ("b014_mdqms_q_12_7", "10.7 Has CCPs & their Critical Limits verified?"),
            ("b014_mdqms_q_12_8", "10.8 Has PRPs & OPRPs verified?"),
            ("b014_mdqms_q_12_9", "10.9 Has Control Measures verified?"),
            ("b014_mdqms_q_12_10", "10.10 Has Specific Production Technologies verified?"),
            ("b014_mdqms_q_12_11", "10.11 Has Validation verified?"),
            ("b014_mdqms_q_12_12", "10.12 Evaluation of Internal Audit"),
            ("b014_mdqms_q_12_13", "10.13 Evaluation of MRM"),
            ("b014_mdqms_q_12_14", "10.14 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_mdqms_q_12_15", "10.15 Are the Area of Concern (AOC) raised have been addressed correctly?"),
            ("b014_mdqms_q_12_16", "10.16 Do the Details of AOC support Management Standard Reference Clause against which it is given?"),
            ("b014_mdqms_q_12_17", "10.17 Has the auditor made Declaration of Non-Conflict of Interest?"),
            ("b014_mdqms_q_12_18", "10.18 Has auditor made recommendation for conduct of Registration audit?"),
            ("b014_mdqms_q_12_19", "10.19 In case of Remote audit Effectiveness of ICT tool mentioned?"),
            ("b014_mdqms_q_12_20", "10.20 Has the standard specific requirement been properly mentioned in audit report."),
            ("b014_mdqms_q_12_22", "10.22 Mention the Revised Audit Report Number?"),
        ],
    },
    "11": {
        "document_title": "Additional FSSC\n22000 V6\nrequirements (If\napplicable)",
        "rows": [
            ("b014_food_q_11_1", "11.1 Has Organization Profile is properly filled in the report"),
            ("b014_food_q_11_2", "11.2 Applicable information for Head office/ Off-Site and Multisite are filled in the report"),
            ("b014_food_q_11_3", "11.3 Is audit details & Scope are adequately filled"),
            ("b014_food_q_11_4", "11.4 Has the auditor filled any deviation in audit plan"),
            ("b014_food_q_11_5", "11.5 Audit team are filled properly"),
            ("b014_food_q_11_6", "11.6 Management system documentation including the ability to meet statutory, regulatory and customer"),
            ("b014_food_q_11_7", "11.7 Has organizational planning and control Status with regard to: Key performance, Processes, Objectives, Operation of management system addressed"),
            ("b014_food_q_11_8", "11.8 Has operational planning and control including an overview of PRPs, HACCP system and level of controls established"),
        ],
    },
    "12": {
        "document_title": "CAP from client",
        "rows": [
            ("b014_food_q_12_1", "12.1 Is Corrective Action appropriate?"),
            ("b014_food_q_12_2", "12.2 Is timeline of closing the CAP achieved?"),
        ],
    },
    "13": {
        "document_title": "Scope",
        "rows": [
            ("b014_food_q_13_1", "Any change in scope being recommended by the auditor"),
        ],
    },
    "15": {
        "document_title": "B019 - Stage 2\nAuditor Allocation",
        "rows": [
            ("b014_mdqms_q_15_1", "15.1 Are audit Man-days, audit Team and Technical Area/Category/Sub-category/Sub-sub category code is as per the B012?"),
            ("b014_mdqms_q_15_2", "15.2 Is COI Confirmed and Accepted from the audit Team and Client?"),
            ("b014_mdqms_q_15_3", "15.3 Are all shifts covered in the audit timings?"),
            ("b014_mdqms_q_15_4", "15.4 Are Specific Requirements filled in the form as per the Scope and Requirement?"),
            ("b014_mdqms_q_15_5", "15.5 Have the applicable Statutory /Regulatory / Technological /Other Requirements been addressed?"),
            ("b014_mdqms_q_15_6", "15.6 Have changes since last audit intimated to auditor, if any?"),
        ],
    },
    "16": {
        "document_title": "B004 - Stage 2\nAudit Plan",
        "rows": [
            ("b014_mdqms_q_16_1", "16.1 Have Audit Criteria and Audit Objective specific to the organisation been addressed?"),
            ("b014_mdqms_q_16_2", "16.2 Have Client Function/ Processes specific to the Scope and Management Standard of the organisation been mentioned?"),
            ("b014_mdqms_q_16_3", "16.3 Have all shifts and sites (Head office/Offsite/ temporary or multi-site) been covered?"),
            ("b014_mdqms_q_16_4", "16.4 Is time appropriately bifurcated for every Function/ Processes and sites as per the criticality and as per applicable standard guidelines?"),
            ("b014_mdqms_q_16_5", "16.5 Are Client Function/ Processes scheduled for audit as per SAP?"),
        ],
    },
    "17": {
        "document_title": "Stage 2 - RA\nRegistration audit\nReport",
        "rows": [
            ("b014_mdqms_q_17_1", "17.1 Is Opening Closing Meeting Presentation filled"),
            ("b014_mdqms_q_17_2", "17.2 Verification of CCPs & their Critical Limits, PRPs & OPRPs, Control Measures, Specific Production Technologies, Verification"),
            ("b014_mdqms_q_17_3", "17.3 Traceability requirements & Mock Recall"),
            ("b014_mdqms_q_17_4", "17.4 Temperature Indicating/ Recording equipment with Calibration Status"),
            ("b014_mdqms_q_17_5", "17.5 Verification"),
            ("b014_mdqms_q_17_6", "17.6 Internal audit and MRM"),
            ("b014_mdqms_q_17_7", "17.7 Is the laboratory for above results approved from appropriate Accreditation Body? For reference, NABL, EIAC, etc."),
            ("b014_mdqms_q_17_8", "17.8 Hygiene Practices and Food Safety Policies (Visitors'/ Newellery, etc.)"),
            ("b014_mdqms_q_17_9", "17.9 Exporting country names and regulations"),
            ("b014_mdqms_q_17_10", "17.10 Laboratory name and Test Results - Equipment's, Food contact surfaces, Hand Swabs, Packaging materials migration, Food product"),
            ("b014_mdqms_q_17_11", "17.11 Appropriate phrasing for Opportunities for Further Improvement and Observations"),
            ("b014_mdqms_q_17_12", "17.12 Other Shifts Verification. If not, include in future"),
            ("b014_mdqms_q_17_13", "17.13 Temporary Site Details"),
            ("b014_mdqms_q_17_14", "17.14 Other locations/sites' objective evidence"),
            ("b014_mdqms_q_17_15", "17.15 Confirmation of Closure with evidence of AOCs / Observations / OFIs (in FSMS/ HACCP if done) raised during last visit filled"),
            ("b014_mdqms_q_17_16", "17.16 Do the Details of nonconformity support Management Standard Reference Clause against which it is given?"),
            ("b014_mdqms_q_17_17", "17.17 Is any NCR phrased to indicate Critical(for FSSC) /Major and/or is not reported as Critical(for FSSC) /Major?"),
            ("b014_mdqms_q_17_18", "17.18 Has auditor made recommendation for Certification?"),
            ("b014_mdqms_q_17_19", "17.19 Has Supplementary audit been filled in case of Critical / Major NCR?"),
            ("b014_mdqms_q_17_20", "17.20 Are Client Function/ Processes not observed due to non-operational during the audit, then must be reported and scheduled for audit for the next Surveillance audits in SAP?"),
            ("b014_mdqms_q_17_21", "17.21 Process Approach & PDCA followed"),
            ("b014_mdqms_q_17_22", "17.22 Are evidence collected tangible/satisfactory as per the scope?"),
            ("b014_mdqms_q_17_23", "17.23 Control over Outsourced Processes"),
            ("b014_mdqms_q_17_24", "17.24 In case of Remote audit Effectiveness of ICT tool mentioned?"),
            ("b014_mdqms_q_17_25", "17.25 Mention the Revised Audit Report Number?"),
            ("b014_mdqms_q_17_26", "17.26 Are their any changes from stage 1 audit report regarding change of address, scope or Legal Status?"),
        ],
    },
    "18": {
        "document_title": "Additional FSSC\n22000 V6\nrequirements (If\napplicable)",
        "rows": [
            ("b014_mdqms_q_18_1", "18.1 Has Head office details, audit details,scope, Audit plan deviation and audit team details are adequately filled in head office audit report (if applicable)"),
            ("b014_mdqms_q_18_2", "18.2 Does summary for FSMS Functions controlled by head office, Executive summary & Summary of audit findings and Non-conformity table is filled properly in head office audit report (if applicable)"),
            ("b014_mdqms_q_18_3", "18.3 Does Organization and Audit details with previous audit details are filled in the report"),
            ("b014_mdqms_q_18_4", "18.4 Are audit results are adequately filled in the report"),
            ("b014_mdqms_q_18_5", "18.5 Does audit duration table details adequate"),
            ("b014_mdqms_q_18_6", "18.6 Does FSSC additional requirement adequately filled and summary given is adequate"),
            ("b014_mdqms_q_18_7", "18.7 Are there satisfactory commentary given for the relevant ISO 22000 Clauses in the report"),
            ("b014_mdqms_q_18_8", "18.8 Has relevant PRP standard table is filled adequately"),
            ("b014_food_q_18_9", "18.9 Does NC raised in the above are adequate to the Clauses it is given"),
            ("b014_food_q_18_10", "18.10 Has any clause given reflected as Non Applicable than justification is provided"),
            ("b014_food_q_18_11", "18.11 Has requirements of interpretation articles/BOS decision list are adequately covered"),
        ],
    },
    "19": {
        "document_title": "CAP from client",
        "rows": [
            ("b014_mdqms_q_19_1", "19.1 Is Root Cause properly addressed?"),
            ("b014_food_q_19_2", "19.2 Is Correction adequate?"),
            ("b014_food_q_19_3", "19.3 Is Corrective Action appropriate?"),
            ("b014_food_q_19_4", "19.4 Does any NCR response in CAP indicates non-achievement of objectives?"),
            ("b014_food_q_19_5", "19.5 Is timeline of closing the CAP achieved?"),
        ],
    },
    "20": {
        "document_title": "Scope",
        "rows": [
            ("b014_food_q_20_1", "Scope being recommended for Certification"),
        ],
    },
}
FOOD_B014_STAGE_EXTRA_COMMENT_KEYS = (
    "b014_mdqms_q_11_6",
    "b014_mdqms_q_12_13",
    "b014_mdqms_q_12_14",
    "b014_mdqms_q_12_15",
    "b014_mdqms_q_12_16",
    "b014_mdqms_q_12_17",
    "b014_mdqms_q_12_18",
    "b014_mdqms_q_12_19",
    "b014_mdqms_q_12_20",
    "b014_mdqms_q_12_22",
    "b014_food_q_11_1",
    "b014_food_q_11_2",
    "b014_food_q_11_3",
    "b014_food_q_11_4",
    "b014_food_q_11_5",
    "b014_food_q_11_6",
    "b014_food_q_11_7",
    "b014_food_q_11_8",
    "b014_food_q_12_1",
    "b014_food_q_12_2",
    "b014_food_q_13_1",
    "b014_mdqms_q_17_25",
    "b014_mdqms_q_17_26",
    "b014_food_q_18_9",
    "b014_food_q_18_10",
    "b014_food_q_18_11",
    "b014_food_q_19_2",
    "b014_food_q_19_3",
    "b014_food_q_19_4",
    "b014_food_q_19_5",
    "b014_food_q_20_1",
    "b014_q_7_advance_notice",
    "b014_q_5_2",
    "b014_q_5_3",
    "b014_q_5_4",
    "b014_q_2_8",
)
FOOD_B014_STAGE_EXTRA_COMMENT_KEYS = tuple(dict.fromkeys((
    *FOOD_B014_STAGE_EXTRA_COMMENT_KEYS,
    *(
        key
        for section_group in (FOOD_B014_REA_B001_SECTIONS, FOOD_B014_SA_B001_SECTIONS)
        for section in section_group
        for key, _requirement in section["rows"]
        if key.startswith(("b014_food_rea_q_", "b014_food_sa_q_"))
    ),
)))
FOOD_B014_STAGE_EXTRA_STATUS_KEYS = tuple(f"{key}_status" for key in FOOD_B014_STAGE_EXTRA_COMMENT_KEYS)
TECHNICAL_MATRIX_STAGES = [
    {"key": "stage1", "label": "Stage 1 (PRA)", "cycles": ["initial"]},
    {"key": "stage2", "label": "Stage 2 (RA)", "cycles": ["initial"]},
    {"key": "surveillance", "label": "Surveillance (SA1 & SA2)", "cycles": ["surveillance"]},
    {"key": "recertification", "label": "Recertification", "cycles": ["recertification"]},
]
TECHNICAL_APPLICABLE_SECTIONS = [
    {
        "title": "Additional Questionnaire for ISO 14001:2015",
        "category": "B058",
        "standard": "EMS",
        "rows": [
            ("technical_b058_1_1_status", "1.1 Type of air emissions and activities mentioned?"),
            ("technical_b058_1_2_status", "1.2 Details of solid and hazardous wastes covered?"),
            ("technical_b058_1_3_status", "1.3 List of significant environmental impacts?"),
            ("technical_b058_1_4_status", "1.4 Details of waste management license copies?"),
        ],
    },
    {
        "title": "Additional Questionnaire for ISO 45001:2018",
        "category": "B060",
        "standard": "OHSMS",
        "rows": [
            ("technical_b060_2_1_status", "2.1 Identified risks adequately mentioned?"),
            ("technical_b060_2_2_status", "2.2 Adequate details of key hazardous materials / sources of hazardous materials along with applicable legislation mentioned?"),
            ("technical_b060_2_3_status", "2.3 Are all required details related to the initial occupational hazards / risks review exercise filled?"),
        ],
    },
    {
        "title": "Corrective Action Request & Plan from Client",
        "category": "B021",
        "rows": [
            ("technical_b021_standard_requirement_status", "Have the requirements of the standard / procedure against which NCR(s) have been raised been addressed correctly?"),
        ],
    },
    {
        "title": "Non-Conformity & Corrective Action Form",
        "category": "Non-Conformity & Corrective Action Form",
        "rows": [
            ("technical_cap_failure_statement_1_status", "1. Have the failure statements of the NCR(s) been correctly addressed?"),
            ("technical_cap_failure_statement_2_status", "2. Have failure statements of the NCR(s) been correctly addressed?"),
            ("technical_cap_root_cause_status", "3. Is Root Cause properly addressed?"),
            ("technical_cap_correction_status", "4. Is Correction adequate?"),
            ("technical_cap_corrective_action_status", "5. Is Corrective Action appropriate?"),
            ("technical_cap_objectives_status", "6. Does any NCR response in CAP indicate non-achievement of objectives?"),
            ("technical_cap_timeline_status", "7. Is the timeline for closing the CAP achieved?"),
            ("technical_cap_correction_verification_status", "8. Is verification of correction accepted?"),
            ("technical_cap_proposed_action_status", "9. Is the proposed Corrective Action accepted?"),
            ("technical_cap_closure_approval_status", "10. Is the closure approved by the originator / Team Leader?"),
        ],
    },
]


def _technical_matrix_section(title, rows, standard=None):
    matrix_rows = []
    for key, requirement, group in rows:
        matrix_rows.append({
            "key": key,
            "requirement": requirement,
            "group": group,
            "fields": [
                {
                    "stage": stage["key"],
                    "label": stage["label"],
                    "name": f"{key}_{stage['key']}",
                    "id": f"{key}_{stage['key']}",
                    "cycles": " ".join(stage["cycles"]),
                }
                for stage in TECHNICAL_MATRIX_STAGES
            ],
        })
    return {"title": title, "standard": standard, "rows": matrix_rows}


TECHNICAL_REQUIREMENTS_SECTION = _technical_matrix_section(
    "Technical Review Requirements Matrix",
    [
        ("technical_requirement_criteria", "Has Audit Criteria and Audit Objective specific to the organisation been addressed?", ""),
        ("technical_requirement_auditees", "Is the Contact Personnel & Auditees table adequately filled?", ""),
        ("technical_requirement_objective_changes", "Have changes to the audit objectives, audit scope or audit criteria been addressed?", ""),
        ("technical_requirement_area_assessed", "Has the area assessed been addressed?", ""),
        ("technical_requirement_conclusion_scope", "Has the commentary on Audit Conclusion / Summary and Appropriateness of the Certification Scope been addressed?", ""),
        ("technical_requirement_site_visit_summary", "Has the summary of site visit been given?", ""),
        ("technical_requirement_qms_non_applicability", "Has non-applicability of clauses specific to QMS been addressed with appropriate justification?", ""),
        ("technical_requirement_aoc_stage1", "In case of Stage 1, has the Area of Concern (AOC) raised been addressed correctly?", ""),
        ("technical_requirement_last_visit_findings", "Has the closure of last visit findings and its effectiveness been addressed?", ""),
        ("technical_requirement_logo_marks", "Have the Logo / Marks / Others been addressed?", ""),
        ("technical_requirement_integration_table", "Has the integration table been filled?", ""),
        ("technical_requirement_current_findings", "Have the audit findings of the current visit been addressed?", ""),
        ("technical_requirement_nc_clause_support", "Do the details of nonconformity support the Management Standard Reference Clause against which it is given?", ""),
        ("technical_requirement_major_ncr", "Does any NCR look Major where it has not been reported as Major?", ""),
        ("technical_requirement_incidents", "Has the auditor provided details of incidents such as a serious accident or serious breach of regulation?", ""),
        ("technical_requirement_temporary_site", "Has the auditor made confirmation and captured data on a temporary site, if applicable?", ""),
        ("technical_requirement_criteria_objective_shifts", "Has the auditor made confirmation on accomplishment of Audit Criteria, Audit Objective and ongoing shifts?", ""),
        ("technical_requirement_certification_recommendation", "Has the auditor made a recommendation for Certification?", ""),
        ("technical_requirement_spa_table", "Has the SPA table been filled in case of SPA?", ""),
        ("technical_requirement_multisite_table", "Has the Multi-Site Organization table been filled, if applicable?", ""),
        ("technical_requirement_audit_programme", "Has the Audit Programme table been filled?", ""),
        ("technical_requirement_recertification_sheet", "Has the recertification sheet been filled in case of REA?", ""),
        ("technical_requirement_conflict_report_acceptance", "Has the Declaration of Non-Conflict of Interest and Report Acceptance been filled by the Lead Auditor?", ""),
    ],
)
TECHNICAL_MATRIX_SECTIONS = [
    TECHNICAL_REQUIREMENTS_SECTION,
    _technical_matrix_section(
        "Review of Common Clauses for QMS, EMS & OHSMS",
        [
            ("technical_common_4_context_climate", "Have the commentaries related to climate change, internal/external issues and needs and expectations of interested parties been addressed?", "4.0 Context of the Organization"),
            ("technical_common_4_context_scope", "Has the scope of the management system for QEO been confirmed?", "4.0 Context of the Organization"),
            ("technical_common_5_policy", "Have the commentaries related to organization policy for QEO, with its evidence of communication and reference, been given?", "5.0 Leadership"),
            ("technical_common_5_roles", "Have the organizational roles, responsibilities and authorities been addressed?", "5.0 Leadership"),
            ("technical_common_6_risks", "Have the risks and opportunities been addressed?", "6.0 Planning"),
            ("technical_common_6_actions", "Have the actions to address risks and opportunities been given?", "6.0 Planning"),
            ("technical_common_6_objectives", "Have the Quality, Environment and OH&S objectives and planning to achieve them been addressed?", "6.0 Planning"),
            ("technical_common_7_support", "Have the commentaries on HR functions such as resources, awareness, competence and documentation been addressed?", "7.0 Support"),
            ("technical_common_8_operations", "Have the commentaries related to operational planning and control been given?", "8.0 Operations"),
            ("technical_common_9_performance", "Have the commentaries on Internal Audit and MRM with adequate evidence been given?", "9.0 Performance Evaluation"),
            ("technical_common_10_improvement", "Have the commentaries on nonconformities, corrective actions and continual improvement been given?", "10.0 Improvement"),
            ("technical_common_legal_evidence", "Have legal evidences such as factory license and EPA 1986 details been covered?", "Additional common-clause questions"),
            ("technical_common_environment_statement", "Are Environment Statement Form-V, CETP requirements and NGT Orders, if any, verified?", "Additional common-clause questions"),
        ],
    ),
    _technical_matrix_section(
        "Review of Clauses Explicitly for QMS",
        [
            ("technical_qms_5_customer_focus", "Have the commentaries on customer focus by top management been given?", "5.0 Leadership"),
            ("technical_qms_6_planning_changes", "Have any changes related to planning been addressed?", "6.0 Planning"),
            ("technical_qms_7_people_infrastructure", "Have the People, Infrastructure and Environment for the operation of processes been addressed?", "7.0 Support"),
            ("technical_qms_7_monitoring_resources", "Have monitoring and measuring resources been covered?", "7.0 Support"),
            ("technical_qms_7_traceability", "Have measurement and traceability been addressed?", "7.0 Support"),
            ("technical_qms_7_knowledge", "Has organizational knowledge been covered?", "7.0 Support"),
            ("technical_qms_8_requirements", "Have the commentaries related to Requirements for products and services been addressed?", "8.0 Operations"),
            ("technical_qms_8_design", "Have the commentaries on design and development been addressed?", "8.0 Operations"),
            ("technical_qms_8_external_control", "Have the commentaries related to Control of externally provided processes, products and services been addressed?", "8.0 Operations"),
            ("technical_qms_8_outsourced", "Have outsourced processes details been addressed?", "8.0 Operations"),
            ("technical_qms_8_production", "Have the commentaries related to Control of production and service provision been addressed?", "8.0 Operations"),
            ("technical_qms_8_identification", "Have Identification and Traceability been addressed?", "8.0 Operations"),
            ("technical_qms_8_validation", "Have Validation and Verification been addressed?", "8.0 Operations"),
            ("technical_qms_8_release", "Have the commentaries related to Release of products and services been addressed?", "8.0 Operations"),
            ("technical_qms_8_exporting", "Have exporting-country names and regulations been addressed?", "8.0 Operations"),
            ("technical_qms_9_customer_satisfaction", "Customer Satisfaction", "9.0 Performance Evaluation"),
            ("technical_qms_9_analysis", "Analysis and Evaluation", "9.0 Performance Evaluation"),
        ],
        standard="QMS",
    ),
    _technical_matrix_section(
        "Review of Clauses Explicitly for EMS",
        [
            ("technical_ems_6_environmental_aspects", "Have the commentaries related to Environmental aspects and its planning actions addressed with significant environmental impacts?", "6.0 Planning"),
            ("technical_ems_6_compliance", "Have the commentaries related to Compliance Obligations been given?", "6.0 Planning"),
            ("technical_ems_8_emergency", "Have commentaries related to Emergency Preparedness and Response been addressed?", "8.0 Operations"),
            ("technical_ems_8_life_cycle", "Have commentaries related to Life Cycle Perspective from cradle to grave been addressed?", "8.0 Operations"),
            ("technical_ems_9_compliance_eval", "Have the commentaries related to Evaluation of Compliance been addressed?", "9.0 Performance Evaluation"),
            ("technical_ems_9_monitoring", "Are monitoring of air, water and noise covered?", "9.0 Performance Evaluation"),
        ],
        standard="EMS",
    ),
    _technical_matrix_section(
        "Review of Clauses Explicitly for OHSMS",
        [
            ("technical_ohsms_5_worker_participation", "Have the commentaries related to Consultation and Participation of workers been addressed?", "5.0 Leadership"),
            ("technical_ohsms_6_hira", "Have the commentaries related to HIRA been given with adequate number of hazards and risks identified?", "6.0 Planning"),
            ("technical_ohsms_6_legal", "Have the commentaries related to Determination of Legal Requirements and Other Requirements been given?", "6.0 Planning"),
            ("technical_ohsms_8_hazard_reduction", "Have the commentaries related to Eliminating Hazards and Reducing OH&S Risks, including Management of Change, been addressed?", "8.0 Operations"),
            ("technical_ohsms_emergency", "Have commentaries related to Emergency Preparedness and Response been addressed?", "Additional OHSMS questions"),
            ("technical_ohsms_md22_interviews", "Are the employees interviewed as per Clause G 4.1.2 of IAF MD22?", "Additional OHSMS questions"),
            ("technical_ohsms_health_records", "Are health records of employees covered?", "Additional OHSMS questions"),
        ],
        standard="OHSMS",
    ),
]
TECHNICAL_FINAL_ROWS = [
    ("technical_final_scope_details_status", "Has the Auditor covered all the necessary details as per the client certification scope?"),
    ("technical_final_objective_evidence_status", "Does the Audit Report contain adequate objective evidence with supporting comments and additional commentary / notes by the CDR Panel?"),
]


def _technical_response_keys():
    keys = []
    for section in TECHNICAL_APPLICABLE_SECTIONS:
        keys.extend([key for key, _question in section["rows"]])
    for section in TECHNICAL_MATRIX_SECTIONS:
        for row in section["rows"]:
            keys.extend([field["name"] for field in row["fields"]])
    keys.extend([key for key, _question in TECHNICAL_FINAL_ROWS])
    keys.append("technical_review_done_date")
    return tuple(keys)


def _mdqms_b001_sections_for_type(checklist_type):
    if checklist_type not in {"iso22000", "haccp"}:
        return MDQMS_B001_SECTIONS

    sections = []
    for section in MDQMS_B001_SECTIONS:
        section_copy = dict(section)
        override = FOOD_B014_B001_SECTION_OVERRIDES.get(str(section_copy.get("serial") or ""))
        if override:
            section_copy.update(override)
        sections.append(section_copy)
    return sections


def _mdqms_stage_sections_for_type(checklist_type):
    if checklist_type not in {"iso22000", "haccp"}:
        return MDQMS_STAGE_CHECKLIST_SECTIONS

    sections = []
    for serial in sorted(FOOD_B014_STAGE_CHECKLIST_OVERRIDES, key=int):
        sections.append({
            "serial": serial,
            "is_stage2": int(serial) >= 15,
            **FOOD_B014_STAGE_CHECKLIST_OVERRIDES[serial],
        })
    return sections


TECHNICAL_REVIEW_KEYS = _technical_response_keys()
REVIEWER_DECISION_KEYS = (
    "decision_type",
    "issue_accreditation_personnel_name",
    "issue_accreditation_personnel_signature",
    "issue_accreditation_personnel_date",
    "issue_technical_reviewer_name",
    "issue_technical_reviewer_signature",
    "issue_technical_reviewer_date",
    "hold_accreditation_personnel_name",
    "hold_accreditation_personnel_signature",
    "hold_accreditation_personnel_date",
    "hold_technical_reviewer_name",
    "hold_technical_reviewer_signature",
    "hold_technical_reviewer_date",
    "technical_reviewer_final_recommendation",
    "final_decision_authority",
    "reaffirmation_cap_verification_pending",
    "reaffirmation_payment_pending",
    "reaffirmation_other_selected",
    "reaffirmation_other_details",
    "reaffirmation_name",
    "reaffirmation_final_date",
)


def _is_mdqms_standard_text(value):
    normalized = (value or "").upper().replace("-", "").replace(" ", "")
    return "MDQMS" in normalized or "13485" in normalized


def _is_iso22000_standard_text(value):
    normalized = (value or "").upper().replace("-", "").replace(" ", "")
    return "ISO22000" in normalized or "22000" in normalized or "FSMS" in normalized


def _is_haccp_standard_text(value):
    normalized = (value or "").upper().replace("-", "").replace(" ", "")
    return "HACCP" in normalized


def _is_standard_b014_text(value):
    normalized = (value or "").upper().replace("&", "").replace("-", " ")
    return any(marker in normalized for marker in ("ISO 9001", "9001", "QMS", "ISO 14001", "14001", "EMS", "ISO 45001", "45001", "OHSMS"))


def _plan_has_standard(plan, matcher):
    return matcher(getattr(plan, "b001_standard_display", "")) or matcher(getattr(plan, "ms_standards", ""))


def _plan_supported_for_b014_type(plan, checklist_type):
    if checklist_type == "mdqms":
        return _plan_has_standard(plan, _is_mdqms_standard_text)
    if checklist_type == "iso22000":
        return _plan_has_standard(plan, _is_iso22000_standard_text)
    if checklist_type == "haccp":
        return _plan_has_standard(plan, _is_haccp_standard_text)
    return _plan_has_standard(plan, _is_standard_b014_text) and not _plan_has_standard(plan, _is_mdqms_standard_text)


def _b014_labels(checklist_type):
    copied_mdqms_labels = {
        "mdqms": {
            "type": "mdqms",
            "title": "B014 MDQMS Checklist",
            "kicker": "B014 MDQMS Checklist",
            "add_button": "Add B014 MDQMS",
            "save_new": "Save B014 MDQMS",
            "save_edit": "Update B014 MDQMS",
            "empty": "No B014 MDQMS checklist records found.",
            "select_help": "Only acknowledged B004 clients for ISO 13485:2016 / MDQMS are available.",
            "unsupported_standard": "B014 MDQMS form is built only for ISO 13485:2016 / MDQMS companies.",
            "back_url": "b014_mdqms_list",
            "add_url": "b014_mdqms_add",
            "edit_url": "b014_mdqms_edit",
            "standard_value": "MDQMS",
        },
        "iso22000": {
            "type": "iso22000",
            "title": "B014 ISO 22000:2018 Checklist",
            "kicker": "B014 ISO 22000:2018 Checklist",
            "add_button": "Add B014 ISO 22000:2018",
            "save_new": "Save B014 ISO 22000:2018",
            "save_edit": "Update B014 ISO 22000:2018",
            "empty": "No B014 ISO 22000:2018 checklist records found.",
            "select_help": "Only acknowledged B004 clients for ISO 22000:2018 / FSMS are available.",
            "unsupported_standard": "B014 ISO 22000:2018 form is built only for ISO 22000:2018 / FSMS companies.",
            "back_url": "b014_list",
            "add_url": "b014_iso22000_add",
            "edit_url": "b014_iso22000_edit",
            "standard_value": "ISO22000",
        },
        "haccp": {
            "type": "haccp",
            "title": "B014 HACCP Checklist",
            "kicker": "B014 HACCP Checklist",
            "add_button": "Add B014 HACCP",
            "save_new": "Save B014 HACCP",
            "save_edit": "Update B014 HACCP",
            "empty": "No B014 HACCP checklist records found.",
            "select_help": "Only acknowledged B004 clients for HACCP are available.",
            "unsupported_standard": "B014 HACCP form is built only for HACCP companies.",
            "back_url": "b014_list",
            "add_url": "b014_haccp_add",
            "edit_url": "b014_haccp_edit",
            "standard_value": "HACCP",
        },
    }
    if checklist_type in copied_mdqms_labels:
        labels = copied_mdqms_labels[checklist_type]
        form_template_map = {
            "mdqms": "pages/marketing/B014/b014_mdqms_add.html",
            "iso22000": "pages/marketing/B014/b014_iso22000_add.html",
            "haccp": "pages/marketing/B014/b014_haccp_add.html",
        }
        return {
            **labels,
            "list_template": "pages/marketing/B014/b014_list.html",
            "form_template": form_template_map[checklist_type],
        }
    return {
        "type": "standard",
        "title": "B014 Checklist",
        "kicker": "B014 Checklist",
        "add_button": "Add B014",
        "save_new": "Save B014",
        "save_edit": "Update B014",
        "empty": "No B014 checklist records found.",
        "select_help": "Select any acknowledged B004 client. The B014 form is currently built for QMS, EMS and OHSMS only.",
        "unsupported_standard": "B014 form is currently built only for ISO 9001:2015 QMS, ISO 14001:2015 EMS and ISO 45001:2018 OHSMS.",
        "back_url": "b014_list",
        "add_url": "b014_add",
        "edit_url": "b014_edit",
        "list_template": "pages/marketing/B014/b014_list.html",
        "form_template": "pages/marketing/B014/b014_add.html",
    }


def _visible_technical_radio_keys(post_data):
    selected_standard = post_data.get("applicable_standard")
    keys = []
    for section in TECHNICAL_APPLICABLE_SECTIONS:
        section_standard = section.get("standard")
        if section_standard and selected_standard and section_standard != selected_standard:
            continue
        if section_standard and not selected_standard:
            continue
        keys.extend([key for key, _question in section["rows"]])
    keys.extend([key for key, _question in TECHNICAL_FINAL_ROWS])
    return keys


def _missing_reviewer_decision_keys(post_data):
    decision_type = post_data.get("decision_type")
    missing = []
    if not decision_type:
        missing.append("decision_type")
    if decision_type == "issue":
        for key in (
            "issue_accreditation_personnel_name",
            "issue_accreditation_personnel_date",
            "issue_technical_reviewer_name",
            "issue_technical_reviewer_date",
        ):
            if not post_data.get(key):
                missing.append(key)
        if not post_data.get("final_decision_authority"):
            missing.append("final_decision_authority")
    if decision_type == "hold":
        for key in (
            "hold_accreditation_personnel_name",
            "hold_accreditation_personnel_date",
            "hold_technical_reviewer_name",
            "hold_technical_reviewer_date",
        ):
            if not post_data.get(key):
                missing.append(key)

    if not post_data.get("technical_reviewer_final_recommendation"):
        missing.append("technical_reviewer_final_recommendation")

    reaffirmation_active = decision_type == "hold" or post_data.get("final_decision_authority") == "not_granted"
    if reaffirmation_active:
        reason_keys = (
            "reaffirmation_cap_verification_pending",
            "reaffirmation_payment_pending",
            "reaffirmation_other_selected",
        )
        if not any(post_data.get(key) for key in reason_keys):
            missing.append("reaffirmation_reason")
        if post_data.get("reaffirmation_other_selected") and not post_data.get("reaffirmation_other_details"):
            missing.append("reaffirmation_other_details")
    if post_data.get("reaffirmation_name") or post_data.get("reaffirmation_final_date"):
        if not post_data.get("reaffirmation_name"):
            missing.append("reaffirmation_name")
        if not post_data.get("reaffirmation_final_date"):
            missing.append("reaffirmation_final_date")
    return missing


def _visible_b014_question_keys(post_data):
    audit_cycle = post_data.get("audit_cycle")
    keys = {
        "b014_q_2_7",
        "b014_q_8_1",
        "b014_q_8_2",
        "b014_q_8_3",
        "b014_q_8_4",
        "b014_q_8_5",
        "b014_q_8_6",
        "b014_q_10_1",
        "b014_q_10_2",
        "b014_q_10_3",
        "b014_q_10_4",
        "b014_q_10_5",
        "b014_q_10_6",
    }
    if audit_cycle == "initial":
        keys.update({
            "b014_q_1_1", "b014_q_1_2", "b014_q_1_3", "b014_q_1_4", "b014_q_1_5", "b014_q_1_6",
            "b014_q_1_7", "b014_q_1_8", "b014_q_1_9", "b014_q_1_10", "b014_q_1_11",
            "b014_q_4_1", "b014_q_4_2", "b014_q_4_3",
            "b014_q_6_1", "b014_q_6_2", "b014_q_6_3", "b014_q_6_4", "b014_q_6_5", "b014_q_6_6",
            "b014_q_6_7", "b014_q_6_8", "b014_q_6_9", "b014_q_6_10", "b014_q_6_11",
        })
    if audit_cycle in {"surveillance", "recertification"}:
        keys.update({
            "b014_q_2_1", "b014_q_2_2", "b014_q_2_3", "b014_q_2_4", "b014_q_2_5", "b014_q_2_6",
            "b014_q_7_advance_notice", "b014_q_7_1", "b014_q_7_2", "b014_q_7_3", "b014_q_7_4",
            "b014_q_7_5", "b014_q_7_6", "b014_q_7_7", "b014_q_7_8", "b014_q_7_9", "b014_q_7_10",
            "b014_q_7_11", "b014_q_7_12",
            "b014_q_9_1", "b014_q_9_2", "b014_q_9_3",
        })
    if audit_cycle == "recertification":
        keys.update({"b014_q_4_1", "b014_q_4_2", "b014_q_4_3", "b014_q_7_13", "b014_q_7_14"})
    keys.update({"b014_q_3_1", "b014_q_3_2", "b014_q_3_3"})
    if post_data.get("b014_section_5_status") == "applicable":
        keys.update({"b014_q_5_1", "b014_q_5_2", "b014_q_5_3", "b014_q_5_4"})
    return keys


def _remove_disabled_b014_section_keys(keys, post_data):
    section_question_map = {
        "b014_section_1_status": {
            "b014_q_1_1", "b014_q_1_2", "b014_q_1_3", "b014_q_1_4", "b014_q_1_5", "b014_q_1_6",
            "b014_q_1_7", "b014_q_1_8", "b014_q_1_9", "b014_q_1_10", "b014_q_1_11",
        },
        "b014_section_2_status": {
            "b014_q_2_1", "b014_q_2_2", "b014_q_2_3", "b014_q_2_4", "b014_q_2_5", "b014_q_2_6", "b014_q_2_7",
        },
        "b014_section_3_status": {"b014_q_3_1", "b014_q_3_2", "b014_q_3_3"},
        "b014_section_4_status": {"b014_q_4_1", "b014_q_4_2", "b014_q_4_3"},
        "b014_section_5_status": {"b014_q_5_1", "b014_q_5_2", "b014_q_5_3", "b014_q_5_4"},
        "b014_section_6_status": {
            "b014_q_6_1", "b014_q_6_2", "b014_q_6_3", "b014_q_6_4", "b014_q_6_5", "b014_q_6_6",
            "b014_q_6_7", "b014_q_6_8", "b014_q_6_9", "b014_q_6_10", "b014_q_6_11",
        },
        "b014_section_7_status": {
            "b014_q_7_advance_notice", "b014_q_7_1", "b014_q_7_2", "b014_q_7_3", "b014_q_7_4",
            "b014_q_7_5", "b014_q_7_6", "b014_q_7_7", "b014_q_7_8", "b014_q_7_9", "b014_q_7_10",
            "b014_q_7_11", "b014_q_7_12",
        },
        "b014_section_7_recertification_status": {"b014_q_7_13", "b014_q_7_14"},
        "b014_section_8_status": {"b014_q_8_1", "b014_q_8_2", "b014_q_8_3", "b014_q_8_4", "b014_q_8_5", "b014_q_8_6"},
        "b014_section_9_status": {"b014_q_9_1", "b014_q_9_2", "b014_q_9_3"},
        "b014_section_10_status": {"b014_q_10_1", "b014_q_10_2", "b014_q_10_3", "b014_q_10_4", "b014_q_10_5", "b014_q_10_6"},
    }
    enabled_keys = set(keys)
    for section_key, question_keys in section_question_map.items():
        if post_data.get(section_key) == "not_applicable":
            enabled_keys.difference_update(question_keys)
    return enabled_keys


@login_required
def b014_list(request):
    return _b014_list(request, checklist_type="standard")


@login_required
def b014_mdqms_list(request):
    return _b014_list(request, checklist_type="mdqms")


@login_required
def b014_iso22000_list(request):
    return redirect("b014_list")


@login_required
def b014_haccp_list(request):
    return redirect("b014_list")


def _b014_list(request, checklist_type="standard"):
    labels = _b014_labels(checklist_type)
    checklist_rows = B014Checklist.objects.filter(
        active=True,
    ).select_related("b004_plan").order_by("-created_at")
    copied_mdqms_types = {"mdqms", "iso22000", "haccp"}
    if checklist_type in copied_mdqms_types:
        checklist_rows = checklist_rows.filter(checklist_type=checklist_type)
    if is_b004_auditor_user(request.user) and not is_b004_internal_user(request.user):
        checklist_rows = checklist_rows.filter(
            b004_plan__in=assigned_b004_queryset_for_user(request.user)
        )

    return render(
        request,
        labels["list_template"],
        {
            "checklist_rows": checklist_rows,
            "b014_save_message": request.session.pop("b014_save_message", None),
            "b014_labels": labels,
        },
    )


@login_required
def b014_add(request):
    return _b014_form(request, checklist_type="standard")


@login_required
def b014_mdqms_add(request):
    return _b014_form(request, checklist_type="mdqms")


@login_required
def b014_iso22000_add(request):
    return _b014_form(request, checklist_type="iso22000")


@login_required
def b014_haccp_add(request):
    return _b014_form(request, checklist_type="haccp")


@login_required
def b014_edit(request, checklist_id):
    return _b014_edit(request, checklist_id, checklist_type="standard")


@login_required
def b014_mdqms_edit(request, checklist_id):
    return _b014_edit(request, checklist_id, checklist_type="mdqms")


@login_required
def b014_iso22000_edit(request, checklist_id):
    return _b014_edit(request, checklist_id, checklist_type="iso22000")


@login_required
def b014_haccp_edit(request, checklist_id):
    return _b014_edit(request, checklist_id, checklist_type="haccp")


def _b014_edit(request, checklist_id, checklist_type="standard"):
    checklist_queryset = B014Checklist.objects.filter(
        active=True,
    ).select_related("b004_plan")
    copied_mdqms_types = {"mdqms", "iso22000", "haccp"}
    if checklist_type in copied_mdqms_types:
        checklist_queryset = checklist_queryset.filter(checklist_type=checklist_type)
    else:
        checklist_queryset = checklist_queryset.exclude(checklist_type__in=copied_mdqms_types)
    if is_b004_auditor_user(request.user) and not is_b004_internal_user(request.user):
        checklist_queryset = checklist_queryset.filter(
            b004_plan__in=assigned_b004_queryset_for_user(request.user)
        )
    checklist = get_object_or_404(checklist_queryset, pk=checklist_id)
    return _b014_form(request, checklist=checklist, checklist_type=checklist_type)


def _b014_values_from_record(checklist):
    values = {
        "client_name": checklist.client_name or "",
        "audit_team": checklist.audit_team or "",
        "client_permanent_no": checklist.client_permanent_no or "",
        "audit_report_no": checklist.audit_report_no or "",
        "audit_cycle": checklist.audit_cycle or "",
        "audit_type": (checklist.extra_notes or {}).get("audit_type", ""),
        "applicable_standard": checklist.applicable_standard or "",
    }
    values.update(checklist.section_statuses or {})
    values.update(checklist.questionnaire_responses or {})
    values.update(checklist.extra_notes or {})
    values.update(checklist.technical_review_responses or {})
    values.update(checklist.reviewer_decision or {})
    return values


def _b014_form(request, checklist=None, checklist_type="standard"):
    labels = _b014_labels(checklist_type)
    mdqms_b001_sections = _mdqms_b001_sections_for_type(checklist_type)
    mdqms_stage_checklist_sections = _mdqms_stage_sections_for_type(checklist_type)
    plans_queryset = B004AuditPlan.objects.filter(
        active=True,
        acknowledgements__acknowledged=True,
    )
    if is_b004_auditor_user(request.user) and not is_b004_internal_user(request.user):
        plans_queryset = plans_queryset.filter(
            pk__in=assigned_b004_queryset_for_user(request.user).values("pk")
        )

    plans = list(plans_queryset.distinct().order_by("-created_at"))
    _attach_b001_standard(plans)

    if request.method == "POST":
        plan_id = request.POST.get("b004_plan_id")
    elif checklist:
        plan_id = checklist.b004_plan_id
    else:
        plan_id = request.GET.get("plan_id")
    selected_plan = next((plan for plan in plans if str(plan.id) == str(plan_id)), None)
    b014_selection_error = None
    if selected_plan and not _plan_supported_for_b014_type(selected_plan, checklist_type):
        if not checklist:
            special_redirects = (
                ("mdqms", _is_mdqms_standard_text, "b014_mdqms_add"),
                ("iso22000", _is_iso22000_standard_text, "b014_iso22000_add"),
                ("haccp", _is_haccp_standard_text, "b014_haccp_add"),
            )
            if checklist_type == "standard":
                for _type, matcher, url_name in special_redirects:
                    if _plan_has_standard(selected_plan, matcher):
                        return redirect(f"{reverse(url_name)}?plan_id={plan_id}")
            if checklist_type in {"mdqms", "iso22000", "haccp"} and _plan_supported_for_b014_type(selected_plan, "standard"):
                return redirect(f"{reverse('b014_add')}?plan_id={plan_id}")
        b014_selection_error = labels["unsupported_standard"]
        if not checklist:
            selected_plan = None
    source_standard = ""
    if selected_plan:
        source_standard = _format_standard([
            getattr(selected_plan, "b001_standard_display", ""),
            getattr(selected_plan, "ms_standards", ""),
        ])

    if request.method == "POST":
        if not selected_plan:
            return render(
                request,
                labels["form_template"],
                {
                    "plans": plans,
                    "selected_plan": None,
                    "source_standard": source_standard,
                    "b014_record": checklist,
                    "b014_selection_error": b014_selection_error or labels["unsupported_standard"],
                    "technical_applicable_sections": TECHNICAL_APPLICABLE_SECTIONS,
                    "technical_matrix_sections": TECHNICAL_MATRIX_SECTIONS,
                    "technical_matrix_stages": TECHNICAL_MATRIX_STAGES,
                    "technical_final_rows": TECHNICAL_FINAL_ROWS,
                    "mdqms_b001_sections": mdqms_b001_sections,
                    "food_rea_b001_sections": FOOD_B014_REA_B001_SECTIONS,
                    "food_sa_b001_sections": FOOD_B014_SA_B001_SECTIONS,
                    "mdqms_stage_checklist_sections": mdqms_stage_checklist_sections,
                    "mdqms_spa_checklist_sections": MDQMS_SPA_CHECKLIST_SECTIONS,
                    "mdqms_status_options": MDQMS_STATUS_OPTIONS,
                    "mdqms_certification_decisions": MDQMS_CERTIFICATION_DECISIONS,
                    "food_rea_certification_decisions": FOOD_B014_REA_CERTIFICATION_DECISIONS,
                    "b014_labels": labels,
                },
            )
        if checklist_type in {"mdqms", "iso22000", "haccp"}:
            missing_reviewer_keys = (
                []
                if request.POST.get("b014_mdqms_certification_decision")
                else ["b014_mdqms_certification_decision"]
            )
        else:
            missing_reviewer_keys = _missing_reviewer_decision_keys(request.POST)
        b014_form_values = {
            key: request.POST.get(key, "")
            for key in (
                "client_name",
                "audit_team",
                "client_permanent_no",
                "audit_report_no",
                "audit_cycle",
                "audit_type",
                "applicable_standard",
                *B014_SECTION_KEYS,
                *B014_QUESTION_KEYS,
                *MDQMS_B001_COMMENT_KEYS,
                *MDQMS_B001_STATUS_KEYS,
                *MDQMS_STAGE_COMMENT_KEYS,
                *MDQMS_STAGE_STATUS_KEYS,
                *FOOD_B014_STAGE_EXTRA_COMMENT_KEYS,
                *FOOD_B014_STAGE_EXTRA_STATUS_KEYS,
                *MDQMS_SPA_COMMENT_KEYS,
                *MDQMS_SPA_STATUS_KEYS,
                *MDQMS_B001_SECTION_STATUS_KEYS,
                *MDQMS_APPROVAL_KEYS,
                *MDQMS_CERTIFICATION_DECISION_KEYS,
                *B014_TEXT_KEYS,
                *TECHNICAL_REVIEW_KEYS,
                *REVIEWER_DECISION_KEYS,
            )
        }
        if missing_reviewer_keys:
            validation_error = (
                "Please select a certification decision."
                if checklist_type in {"mdqms", "iso22000", "haccp"}
                else "Please complete each visible reviewer decision item."
            )
            return render(
                request,
                labels["form_template"],
                {
                    "plans": plans,
                    "selected_plan": selected_plan,
                    "source_standard": source_standard,
                    "b014_record": checklist,
                    "b014_form_values": b014_form_values,
                    "b014_validation_error": validation_error,
                    "technical_applicable_sections": TECHNICAL_APPLICABLE_SECTIONS,
                    "technical_matrix_sections": TECHNICAL_MATRIX_SECTIONS,
                    "technical_matrix_stages": TECHNICAL_MATRIX_STAGES,
                    "technical_final_rows": TECHNICAL_FINAL_ROWS,
                    "mdqms_b001_sections": mdqms_b001_sections,
                    "food_rea_b001_sections": FOOD_B014_REA_B001_SECTIONS,
                    "food_sa_b001_sections": FOOD_B014_SA_B001_SECTIONS,
                    "mdqms_stage_checklist_sections": mdqms_stage_checklist_sections,
                    "mdqms_spa_checklist_sections": MDQMS_SPA_CHECKLIST_SECTIONS,
                    "mdqms_status_options": MDQMS_STATUS_OPTIONS,
                    "mdqms_certification_decisions": MDQMS_CERTIFICATION_DECISIONS,
                    "food_rea_certification_decisions": FOOD_B014_REA_CERTIFICATION_DECISIONS,
                    "b014_labels": labels,
                },
            )

        checklist_data = {
            "b004_plan": selected_plan,
            "client_name": selected_plan.company_name or selected_plan.cpn or selected_plan.arn,
            "audit_team": request.POST.get("audit_team") or None,
            "client_permanent_no": selected_plan.cpn,
            "audit_report_no": selected_plan.arn,
            "audit_cycle": request.POST.get("audit_cycle") or None,
            "checklist_type": checklist_type,
            "applicable_standard": request.POST.get("applicable_standard") or labels.get("standard_value") or None,
            "section_statuses": {
                key: request.POST.get(key, "")
                for key in B014_SECTION_KEYS
            },
            "questionnaire_responses": {
                key: request.POST.get(key, "")
                for key in B014_QUESTION_KEYS
            },
            "extra_notes": {
                key: request.POST.get(key, "")
                for key in B014_TEXT_KEYS
            },
            "technical_review_responses": {
                key: request.POST.get(key, "")
                for key in TECHNICAL_REVIEW_KEYS
            },
            "reviewer_decision": {
                key: request.POST.get(key, "")
                for key in REVIEWER_DECISION_KEYS
            },
        }
        checklist_data["section_statuses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_B001_SECTION_STATUS_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_B001_COMMENT_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_STAGE_COMMENT_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in FOOD_B014_STAGE_EXTRA_COMMENT_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_SPA_COMMENT_KEYS
        })
        checklist_data["extra_notes"]["audit_type"] = request.POST.get("audit_type", "")
        checklist_data["extra_notes"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_APPROVAL_KEYS
        })
        selected_mdqms_decision = request.POST.get("b014_mdqms_certification_decision", "")
        checklist_data["extra_notes"].update({
            key: (
                request.POST.get(key, "")
                if key == "b014_mdqms_certification_decision"
                or (selected_mdqms_decision and key.startswith(f"b014_mdqms_certification_{selected_mdqms_decision}_"))
                else ""
            )
            for key in MDQMS_CERTIFICATION_DECISION_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_B001_STATUS_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_STAGE_STATUS_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in FOOD_B014_STAGE_EXTRA_STATUS_KEYS
        })
        checklist_data["questionnaire_responses"].update({
            key: request.POST.get(key, "")
            for key in MDQMS_SPA_STATUS_KEYS
        })
        if checklist:
            for field, value in checklist_data.items():
                setattr(checklist, field, value)
            checklist.save()
            request.session["b014_save_message"] = f"{labels['title']} is updated."
        else:
            B014Checklist.objects.create(**checklist_data, created_by=request.user)
            request.session["b014_save_message"] = f"{labels['title']} is saved."
        return redirect(labels["back_url"])

    b014_form_values = _b014_values_from_record(checklist) if checklist else None
    return render(
        request,
        labels["form_template"],
        {
            "plans": plans,
            "selected_plan": selected_plan,
            "source_standard": source_standard,
            "b014_record": checklist,
            "b014_form_values": b014_form_values,
            "b014_selection_error": b014_selection_error,
            "technical_applicable_sections": TECHNICAL_APPLICABLE_SECTIONS,
            "technical_matrix_sections": TECHNICAL_MATRIX_SECTIONS,
            "technical_matrix_stages": TECHNICAL_MATRIX_STAGES,
            "technical_final_rows": TECHNICAL_FINAL_ROWS,
            "mdqms_b001_sections": mdqms_b001_sections,
            "food_rea_b001_sections": FOOD_B014_REA_B001_SECTIONS,
            "food_sa_b001_sections": FOOD_B014_SA_B001_SECTIONS,
            "mdqms_stage_checklist_sections": mdqms_stage_checklist_sections,
            "mdqms_spa_checklist_sections": MDQMS_SPA_CHECKLIST_SECTIONS,
            "mdqms_status_options": MDQMS_STATUS_OPTIONS,
            "mdqms_certification_decisions": MDQMS_CERTIFICATION_DECISIONS,
            "food_rea_certification_decisions": FOOD_B014_REA_CERTIFICATION_DECISIONS,
            "b014_labels": labels,
        },
    )
