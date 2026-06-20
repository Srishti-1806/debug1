import json
from decimal import Decimal, InvalidOperation

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.dateparse import parse_date
from home.models.b001_models import B001Form
from home.models.b001c_models import B001CForm
from home.models.b004_models import B004AuditPlan
from home.models.b030_models import B030Auditee, B030AuditFinding, B030AuditReport
from home.services.b004_auditor_access import (
    assigned_b004_queryset_for_user,
    is_b004_auditor_user,
    is_b004_internal_user,
)


B030_EVIDENCE_MAX_BYTES = 1024 * 1024
B030_STAGE_CHOICES = ("stage_1", "stage_2", "spa")


STAGE1_REVIEW_POINTS = [
    "Review the client's site-specific conditions",
    "Provide details of activities and processes\nthat take place during other/night shift working",
    "Verify the plans for corrective actions to be\nappropriate to the significance of the effects of\nthe nonconformities encountered, including the\nenvironmental impact(s). (Applicable for EMS only)",
    "Briefly assess additional hazards that may arise\nat the boundaries to the organization (OHSMS specific)",
    "Evaluate the adequacy of the OHS hazards\nidentified for the scope of the organization's\nactivities (OHSMS specific)",
    "Briefly assess the processes and equipment\nused by the client (Applicable for QMS only)",
    "Review the client's status and provide details\nregarding requirements, with respect to the identification\nof key performance or significant aspects, hazards, processes,\nobjectives and operation of the client's management system",
    "Briefly assess any issues that require\nspecial attention during the Stage 2 audit",
    "Any significant concerns or changes which\nwould lead to postponement or cancellation of stage 2",
    "Decide temporary sites in consent with\nclient for onsite validation",
    "Briefly develop a plan for the on-site\nevaluation of temporary sites including where applicable -\n1)a representative sample of high complexity\ntemporary sites; and\n2)a representative sample of medium complexity\ntemporary sites; and\n3)if only low complexity temporary sites exist, then a\nrepresentative sample of low complexity temporary sites",
    "Provide detail of levels of controls\nestablished by the organization\n(in case of multisite clients)",
    "Review of the Audit Programme listed\nin B019 Assessor Allocation of Central Function",
    "If there are any deviations in Audit Programme w.r.t.\nSampling of Sites in Multi site organization, then please\nspecify the same here (specific to multi-site clients)",
    "Suitability of Registration Assessment\n(QMS, EMS & OHSMS -Stage 2) assessor days Allocation\nand review of any justification if required.",
    "Organization’s Readiness for Registration\nAssessment (Stage 2) and Time scale for onsite conduct.",
    "Briefly assess the Management Review and QMS,\nEMS & OHSMS Internal Audit records in case\nif these have been conducted.",
    "Review of Completeness and Accurate B058\n(EMS) and B060 (OHSMS) Questionnaire",
    "Re-validation of the scoring of Integration\npoints on the value already given by\nthe client (Please refer Appendix C of PRA B019)",
    "If there are any deviations w.r.t. Scoring,\nthen please specify the same in the given\nbelow table with the respective changes in score.",
]

IT_STAGE2_READINESS_POINTS = [
    "Employees & Shifts",
    "Review of Completeness and Accurate\nAdditional Questionnaires",
    "Review the client's site-specific conditions",
    "Provide details of activities and processes that\ntake place during other/night shift working",
    "Briefly assess the processes and equipment\nused by the client (QMS Specific) *",
    "Review the client's status and provide details\nregarding requirements, with respect to the\nidentification of key performance or\nsignificant aspects, hazards, processes,\nobjectives and operation of the client's\nmanagement system (QMS- Specific) *",
    "Provide details of Statutory /Regulatory\nRequirement associated with the\nManufacturing of Product or Provision of\nservices (QMS- Specific) *",
    "Suitability of Registration Audit Man-days\nAllocation and review of any justification if\nrequired.",
    "Briefly assess the Management Review and\nInternal Audit records in case these have been\nconducted.",
    "Organization's Readiness for Registration\nAudit and Time scale for onsite conduct.",
    "Briefly assess any issues that require special\nattention during the Stage 2 audit",
    "Any significant concerns or changes which\nwould lead to postponement or cancellation of\nstage 2",
    "Decide temporary sites in consent from client\nfor onsite validation",
    "Provide detail of levels of control established\nby the organization (in case of multi-site\nclients)",
    "Review of the Audit Programme listed in\nB019 Assessor Allocation of Central Function\n\nIf there are any deviations in Audit\nProgramme w.r.t. Sampling of Sites in Multi\nsite organization, then please specify the same\nhere\n(specific to multi-site clients)",
    "Any list of information and records that can\nbe required for examination during stage-2\n(AIMS Specific)",
]

IT_ISMS_SAMPLING_POINTS = [
    "Adequate level of sampling to be done for\nthe following:\n1. The results of internal audits of the central\noffice (if appropriate) and the sites",
    "2. The results of management review",
    "3. Variations in the size of the sites",
    "4. Variations in the business purpose of the\nsites",
    "5. Complexity of the information systems at\nthe different sites",
    "6. Variations in working practices",
    "7. Variations in activities undertaken",
    "8. Variations of design and operation of\ncontrols",
    "9. Potential interaction with critical\ninformation systems or information systems\nprocessing sensitive information;",
    "10. Any differing legal requirements",
    "11. Geographical and cultural aspects",
    "12. Risk situation of the sites",
    "13. Information security incidents at the\nspecific sites",
]

IT_SMS_SAMPLING_POINTS = [
    "a) Adequate level of sampling to be done for\nthe following:\ni) Locations, e.g. site sizes or use of\ntemporary site which are covered by the SMS\nbut are not in the scope of certification;",
    "ii) Services;",
    "iii) Customers;",
    "iv) Other Parties (internal groups, suppliers,\ncustomers acting as supplier) involved in the\nprovision of services",
    "v) Languages",
    "vi) Consistency of approach across all shifts;",
    "vii) Location Variations of the SMS",
    "viii) Legal and regulatory requirements",
    "b) Selection of representative sample based\nupon judgement, reflecting the factors\npresented above as well as a random\nSample.",
    "c) Preparation of audit plan as per above\nfactors. Coverage of representative\nsamples of the full scope of the SMS within\nthe three years period between certification\naudits in Audit Plan.",
]

INTEGRATION_POINTS = [
    "Integrated Documentation Set, Including Work Instructions to a Good Level of Development, as Appropriate (1-15)",
    "Management Reviews that consider the overall business strategy and plan (1-10)",
    "Integrated Approach to Internal Audits (1-10)",
    "Integrated Approach to Policy and Objectives (1-15)",
    "Integrated Approach to Systems Processes (1-10)",
    "Integrated approach to improvement mechanisms, corrective/preventive action, measurement and continual improvement (1-15)",
    "Planning, with good use of business wide risk management approaches (1-10)",
    "Integrated management support and responsibilities (1-15)",
    "Total (out of 100)",
]

PIMS_AUDIT_TRAIL = [
    "Verification of client's ISMS implementation.\n\nNote: To be filled in case if PIMS audit is being conducted separately from ISMS & 0.5 man-days are increasing.",
    "5.1 General",
    "5.2 Context of the organization\n5.2.1 Understanding the organization and its context\n5.2.2 Understanding the needs and expectations of interested parties\n5.2.3 Determining the scope of the information security management system\n5.2.4 Information security management system",
    "5.3 Leadership\n5.3.1 Leadership and commitment\n5.3.2 Policy\n5.3.3 Organizational roles, responsibilities and authorities",
    "5.4 Planning\n5.4.1 Actions to address risks and opportunities",
    "5.4.2 Information security objectives and planning to achieve them",
    "5.5 Support\n5.5.1 Resources\n5.5.2 Competence",
    "5.5.3 Awareness\n5.5.4 Communication\n5.5.5 Documented information",
    "5.6 Operation\n5.6.1 Operational planning and control\n5.6.2 Information security risk assessment\n5.6.3 Information security risk treatment",
    "5.7 Performance evaluation\n5.7.1 Monitoring, measurement, analysis and evaluation\n5.7.2 Internal audit\n5.7.3 Management review",
    "5.8 Improvement\n5.8.1 Nonconformity and corrective action\n5.8.2 Continual improvement",
    "6 PIMS-specific requirements\n6.1 General",
    "6.2 Information security policies\n6.2.1 Management direction for information security",
    "6.3 Organization of information security\n6.3.1 Internal organization\n6.3.2 Mobile devices and teleworking",
    "6.4 Human resource security\n6.4.1 Prior to employment\n6.4.2 During employment\n6.4.3 Termination and change of employment",
    "6.5 Asset management\n6.5.1 Responsibility for assets\n6.5.2 Information classification\n6.5.3 Media handling",
    "6.6 Access control\n6.6.1 Business requirements of access control\n6.6.2 User access management\n6.6.3 User responsibilities\n6.6.4 System and application access control",
    "6.7 Cryptography\n6.7.1 Cryptographic controls",
    "6.8 Physical and environmental security\n6.8.1 Secure areas\n6.8.2 Equipment",
    "6.9 Operations security\n6.9.1 Operational procedures and responsibilities\n6.9.2 Protection from malware\n6.9.3 Backup\n6.9.4 Logging and monitoring\n6.9.5 Control of operational software\n6.9.6 Technical vulnerability management\n6.9.7 Information systems audit considerations",
    "6.10 Communications security\n6.10.1 Network security management\n6.10.2 Information transfer",
    "6.11 Systems acquisition, development and maintenance\n6.11.1 Security requirements of information systems\n6.11.2 Security in development and support processes\n6.11.3 Test data",
    "6.12 Supplier relationships\n6.12.1 Information security in supplier relationships\n6.12.2 Supplier service delivery management",
    "6.13 Information security incident management\n6.13.1 Management of information security incidents and improvements",
    "6.14 Information security aspects of business continuity management\n6.14.1 Information security continuity\n6.14.2 Redundancies",
    "6.15 Compliance\n6.15.1 Compliance with legal and contractual requirements\n6.15.2 Information security reviews",
    "7 Additional ISO/IEC 27002 guidance for PII controllers\n7.1 General",
    "7.2 Conditions for collection and processing\n7.2.1 Identify and document purpose\n7.2.2 Identify lawful basis",
    "7.2.3 Determine when and how consent is to be obtained\n7.2.4 Obtain and record consent\n7.2.5 Privacy impact assessment\n7.2.6 Contracts with PII processors\n7.2.7 Joint PII controller\n7.2.8 Records related to processing PII",
    "7.3 Obligations to PII principals\n7.3.1 Determining and fulfilling obligations to PII principals\n7.3.2 Determining information for PII principals\n7.3.3 Providing information to PII principals\n7.3.4 Providing mechanism to modify or withdraw consent\n7.3.5 Providing mechanism to object to PII processing\n7.3.6 Access, correction and/or erasure\n7.3.7 PII controllers' obligations to inform third parties\n7.3.8 Providing copy of PII processed\n7.3.9 Handling requests\n7.3.10 Automated decision making",
    "7.4 Privacy by design and privacy by default\n7.4.1 Limit collection\n7.4.2 Limit processing\n7.4.3 Accuracy and quality\n7.4.4 PII minimization objectives\n7.4.5 PII de-identification and deletion at the end of processing\n7.4.6 Temporary files",
    "7.4.7 Retention\n7.4.8 Disposal\n7.4.9 PII transmission controls",
    "7.5 PII sharing, transfer, and disclosure\n7.5.1 Identify basis for PII transfer between jurisdictions\n7.5.2 Countries and international organizations to which PII can be transferred\n7.5.3 Records of transfer of PII\n7.5.4 Records of PII disclosure to third parties",
    "8 Additional ISO/IEC 27002 guidance for PII processors\n8.1 General",
    "8.2 Conditions for collection and processing\n8.2.1 Customer agreement\n8.2.2 Organization's purposes\n8.2.3 Marketing and advertising use\n8.2.4 Infringing instruction\n8.2.5 Customer obligations\n8.2.6 Records related to processing PII",
    "8.3 Obligations to PII principals\n8.3.1 Obligations to PII principals",
    "8.4 Privacy by design and privacy by default\n8.4.1 Temporary files\n8.4.2 Return, transfer or disposal of PII\n8.4.3 PII transmission controls",
    "8.5 PII sharing, transfer, and disclosure\n8.5.1 Basis for PII transfer between jurisdictions\n8.5.2 Countries and international organizations to which PII can be transferred\n8.5.3 Records of PII disclosure to third parties\n8.5.4 Notification of PII disclosure requests\n8.5.5 Legally binding PII disclosures\n8.5.6 Disclosure of subcontractors used to process PII\n8.5.7 Engagement of a subcontractor to process PII\n8.5.8 Change of subcontractor to process PII",
]

COMMON_AUDIT_TRAIL = [
    {
        "type": "requirement",
        "requirement": "Please use the Plan - Do - Check - Act approach\nand cover the process approach including the Inputs,\nactivities,resources,outputs,\nverification and improvements",
    },
    {"type": "section", "title": "Context of the organization"},
    {
        "type": "requirement",
        "requirement": "4.0 Context of the organization\n4.1 Understanding the organization and its context,\nincluding comments on climate change\n4.2 Understanding the needs and expectations of\ninterested parties\n4.3 Determining the scope of the quality,\nEnvironment and OH&S management\nsystem and its confirmation\n4.4 Quality, Environment & OHSMS management\nsystem and its processes",
    },
    {"type": "section", "title": "Audit of Leadership"},
    {
        "type": "requirement",
        "requirement": "5.1 Leadership and commitment\n5.2 Quality, Environment and OH&S Policy\n5.3 Organizational roles, responsibilities\nand authorities",
    },
    {"type": "section", "title": "Audit of Planning"},
    {
        "type": "requirement",
        "requirement": "Risk and opportunities\n6.1 Actions to address risks and opportunities\n6.2 Quality, Environment and OH&S objectives and\nplanning to achieve them",
    },
    {"type": "section", "title": "Audit of Support"},
    {
        "type": "requirement",
        "requirement": "7.1 Resources\n7.2 Competence\n7.3 Awareness\n7.4 Communication (Including Internal and\nExternal communication)\n7.5 Documented information\n7.5.2 Creating and updating\n7.5.3 Control of documented information",
    },
    {"type": "section", "title": "Audit of Operations"},
    {
        "type": "requirement",
        "requirement": "8.1 Operational planning and control",
    },
    {"type": "section", "title": "Audit of Performance evaluation"},
    {
        "type": "requirement",
        "requirement": "9.1 Monitoring, measurement,\nanalysis and evaluation\n9.2 Internal audit\n9.3 Management review",
    },
    {"type": "section", "title": "Audit of Improvement"},
    {
        "type": "requirement",
        "requirement": "10.1 General\n10.2 Incident, nonconformity and corrective action\n10.3 Continual improvement",
    },
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more\nspace to note such Audit Evidences",
    },
    {
        "type": "requirement",
        "requirement": "Any applicable legal requirement for\nthe management System.",
    },
]

IT_COMMON_AUDIT_TRAIL = [
    {
        "type": "requirement",
        "requirement": "Please use the Plan - Do - Check - Act approach\nand cover the process approach including the Inputs, activities,\nresources, outputs, verification and improvements",
    },
    {"type": "section", "title": "Context of the organization"},
    {
        "type": "requirement",
        "requirement": "4.0 Context of the organization\n4.1 Understanding the organization\nand its context",
    },
    {
        "type": "requirement",
        "requirement": "4.2 Understanding the needs and\nexpectations of interested parties",
    },
    {
        "type": "requirement",
        "requirement": "4.3 Determining the scope of the\ninformation security management\nsystem, Quality management systems,\nservice management system, business\ncontinuity management system, AI\nmanagement system",
    },
    {
        "type": "requirement",
        "requirement": "4.4 Quality management system and\nits processes, Service management\nsystem, Business continuity\nmanagement system, Information\nsecurity management system, AI\nmanagement system",
    },
    {"type": "section", "title": "Audit of Leadership"},
    {"type": "requirement", "requirement": "5.1 Leadership and commitment"},
    {"type": "requirement", "requirement": "5.2 Policy"},
    {
        "type": "requirement",
        "requirement": "5.3 Organizational roles,\nresponsibilities and authorities",
    },
    {"type": "section", "title": "Audit of Planning"},
    {"type": "requirement", "requirement": "6.1 Actions to address risks and\nOpportunities"},
    {
        "type": "requirement",
        "requirement": "6.2 Information security, Business\ncontinuity, Service management and\nQuality objectives, AI Objective and\nplanning to achieve them",
    },
    {"type": "section", "title": "Audit of Support"},
    {"type": "requirement", "requirement": "7.1 Resources"},
    {"type": "requirement", "requirement": "7.2 Competence"},
    {"type": "requirement", "requirement": "7.3 Awareness"},
    {
        "type": "requirement",
        "requirement": "7.4 Communication (Including\nInternal and External\ncommunication)",
    },
    {
        "type": "requirement",
        "requirement": "7.5 Documented information\n7.5.1 General\n7.5.2 Creating and updating\n7.5.3 Control of documented\ninformation",
    },
    {"type": "section", "title": "Audit of Operations"},
    {"type": "requirement", "requirement": "8.1 Operational planning and control"},
    {"type": "section", "title": "Audit of Performance evaluation"},
    {
        "type": "requirement",
        "requirement": "9.1 Monitoring, measurement,\nanalysis and evaluation",
    },
    {"type": "requirement", "requirement": "9.2 Internal audit"},
    {"type": "requirement", "requirement": "9.3 Management review"},
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as\nplanned\nPlease use Blank B030 in case if need\nmore space to note such Audit\nEvidence",
    },
    {
        "type": "requirement",
        "requirement": "Any applicable legal requirement for\nthe management System.",
    },
]

FOOD_COMMON_CLAUSES = [
    {
        "section": "",
        "iso": "Please use the Plan - Do - Check - Act approach and cover the process approach including the Inputs, activities, resources, outputs, verification, and improvements.",
        "haccp": "",
        "height": "short",
    },
    {
        "section": "Context of the organization",
        "iso": "4.1 Understanding the organization and its context.\n(Internal and External Issues)\n4.2 Understanding the needs and expectations of interested parties.\n(Applicable statutory/regulatory and customer requirements)\n4.3 Determining the scope of the food safety management system.\n(include the activities, processes, products, or services)",
        "haccp": "19.1 (Step 1) Identify scope\n(The scope should describe which food products and processes are covered.)",
        "height": "tall",
    },
    {
        "section": "Audit of Leadership",
        "iso": "5.1 Leadership and commitment\n\n5.2 Policy\n\n5.2.1 Establishing the food safety policy.\n5.2.2 Communicating the food safety policy.\n5.3 Organizational roles, responsibilities, and authorities\n5.3.1 Roles are communicated and assigned.\n5.3.2 Food Safety Team Leader - Roles and Responsibilities",
        "haccp": "19.1 (Step 1)\nAssemble HACCP team.\n(assembling a multidisciplinary team)\n5.1 Management commitment to food safety\n(Roles communicated)",
        "height": "tall",
    },
    {
        "section": "Audit of Planning",
        "iso": "6 Planning\nActions to address risks and opportunities.\n\n6.2 Objectives of the food safety management system and planning to achieve them\n6.2.1 Establish objectives for the FSMS.\n6.2.2 Implementation of Food Objectives\n6.3 Planning of changes",
        "haccp": "7. Control of Food Hazards\n(FBOs should be aware of and understand hazards associated with their businesses, and the control measures required to manage these hazards)\n\n5.1 Management commitment to food safety\n(maintaining the integrity of the food hygiene system when changes are planned and implemented)",
        "height": "tall",
    },
    {
        "section": "Audit of Support",
        "iso": "7.1 Resources\n7.1.3 Infrastructure\n7.1.5 Externally developed elements of the food safety management system\n7.1.6 Control of externally provided processes, products, or services\n\n7.2 Competence\n7.3 Awareness\n7.4 Communication\n7.4.2 External Communication\n7.4.3 Internal Communication\n\n7.5 Documented Information\n7.5.2 Creating and updating\n7.5.3 Control of documented information",
        "haccp": "5.1 Management commitment to food safety (the availability of sufficient resources to ensure the effective functioning of the food hygiene system)\n10.1 Awareness and responsibilities\n10.3 Instruction and supervision\n\n9. Establishment - Design of Facilities and Equipment\n9.1 Location and Structure\n9.1.2 Design and layout of food establishment\n13.2.8 Incoming Material\n15. Transportation\n19.11.3 Establish documentation and record keeping (Step 12/Principle 7)",
        "height": "tall",
    },
    {
        "section": "Flow Diagram",
        "iso": "8.5.1.5 Flow diagrams and description of processes",
        "haccp": "19.4 Construct flow diagram (Step 4)",
        "height": "short",
    },
    {
        "section": "PRP's",
        "iso": "8.2 Prerequisite Programmes (PRPs)\n8.2.1; 8.2.2; 8.2.3; 8.2.4\n(Appropriate, Implemented, Approved and Documented)\n- construction, layout of buildings and associated utilities\n- lay-out of premises, including zoning, workspace and employee facilities\n- reception of incoming materials, storage, dispatch, transportation and handling of products\n- clean and disinfecting\n- personal hygiene\n- suitability of equipment and accessibility for cleaning and maintenance\n- pest control, waste and sewage disposal and supporting services\n- supplies of air, water, energy and other utilities",
        "haccp": "8.1 Environmental control\n8.2 Hygienic production\n8.3 Handling, storage, and transport\n8.4 Cleaning, maintenance, and personnel hygiene\n12 Personal Hygiene\n12.1 Health status\n12.2 Illness and injuries\n12.3 Personal cleanliness\n9.2 Cleaning Facilities\n9.2.4 Temperature Facility\n9.2.7 Storage Facility\n9.2.3 Personnel hygiene facilities and toilets\n11.1 Maintenance and cleaning\n11.1.2 Cleaning and disinfection methods and procedures\n11.2 Pest control systems\n11.3 Waste management\n15 Transportation\n13.3 Water\n12.5 Visitors and other persons from outside the establishment",
        "height": "tall",
    },
    {
        "section": "Audit of Operations",
        "iso": "8.1 Operational planning and control (plan, implement, control, maintain and update the processes)\n\n8.3 Traceability system\n(Unique Identification, Documentation, Verification)\n\n8.4 Emergency preparedness and response\n8.9.3 Corrective actions\n8.7 Control of monitoring and measuring\n8.8 Verification related to PRPs and the hazard control plan.\n8.9.4 & 8.9.5 Handling of potentially unsafe products.\n8.9.4.2 Evaluation for release\n8.9.4.3 Disposition of nonconforming products\n8.9.5 Withdrawal/recall",
        "haccp": "13.1.2 Process description\n5 General Principles\n5 (ii) Properly applied prerequisite programmes, which include GHPs\n14.1 Lot identification and traceability\n19.10 Establish corrective actions (Step 10/ Principle 5)\n19.11 Validation of the HACCP plan and verification procedures (Step 11/ Principle 6)\n19.11.1 Validation of the HACCP plan\n19.11.2 Verification procedures\n9.3 Equipment\n13.1.5 Verification\n13.5 Recall procedures - removal from the market of unsafe food",
        "height": "tall",
    },
    {
        "section": "Audit of Hazard Control",
        "iso": "8.5.1 Preliminary steps to enable hazard analysis.\n8.5.1.2 & 8.5.1.3 Characteristics of raw materials, ingredients and product contact materials. Characteristics of end products\n8.5.1.4 Intended use\n8.5.1.5 Description of processes and process environment\n8.5.2 Hazard analysis.\n8.5.3 Validation of control measure(s) and combinations of control measures\n8.5.4 Hazard control plan (HACCP/OPRP plan)\n8.5.4.2 Determination of critical limits and action criteria\n8.5.4.3 Monitoring systems at CCPs and for OPRPs\n8.5.4.4 Actions when critical limits or action criteria are not met\n8.5.4.5 Implementation of the hazard control plan",
        "haccp": "14.2 Product Information\n14.3 Product labelling\n19.2 Describe product (Step 2)\n19.3 Identify intended use and users (Step 3)\n13.2 Key aspects of GHPs\n13.2.1 Time and temperature control\n13.2.2 Specific process steps\n13.2.3 Microbiological physical, chemical and allergen specifications\n13.2.4 Microbiological contamination\n13.2.5 Physical contamination\n13.2.6 Chemical contamination\n13.2.7 Allergen management\n13.2.9 Packaging\n13.3 Water\n19.6 List all potential hazards that are likely to occur and associated with each step, conduct a hazard analysis to identify the significant hazards, and consider any measures to control identified hazards (Steps6/Principle 1)\n19.7 Determine the critical control points (CCPs) (Step 7/ Principle 2)\n19.8 Establish validated critical limits for each CCP (Step 8/ Principle 3)\n13.1.4 Monitoring and Corrective action\n19.9 Establish a monitoring system for each CCP (Step 9/ Principle 4)",
        "height": "tall",
    },
    {
        "section": "Audit of Performance evaluation",
        "iso": "8.6 Updating the information specifying the PRPs and the hazard control plan\n\n9.1 Monitoring, measurement, analysis and evaluation\n9.1.2 Analysis and evaluation\n9.2 Internal audit\n9.3 Management Review\n9.3.2 Management review Input\n9.3.3 Management review Output",
        "haccp": "11.1.3 Monitoring of effectiveness (Cleaning, Disinfection and Pest Control)\n\n5.1 Management commitment to food safety\n(verifying that controls are carried out and working and that documentation is up to date & encouraging continual improvement)\n19.11.2 Verification Procedures (Internal and External Auditing)",
        "height": "tall",
    },
    {
        "section": "Audit of Improvement",
        "iso": "10.1 Nonconformity and corrective action\n10.2 Continual Improvement",
        "haccp": "19.10 Establish corrective actions (Step 10/ Principle 5)\n5.1 Management commitment to food safety\n(encouraging continual improvement)",
        "height": "short",
    },
    {
        "section": "",
        "iso": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences\n\nAny applicable legal requirement for the management System.",
        "haccp": "",
        "height": "short",
    },
]

FOOD_ISO_22000_CLAUSES = [
    "4 Context of Organization\n4.1 The organization shall determine whether climate change is a relevant issue.\n4.2 The organization shall determine whether interested parties can have requirements related to climate change\n10.3 Update of the food safety management system",
    "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences",
]

FOOD_HACCP_CODEX_CLAUSES = [
    "9.1.4 Temporary/Mobile food establishments and vending machines\n14.4 Consumer Education\n18.2 Flexibility for small and/or less developed food businesses",
    "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences",
]

FOOD_SPECIFIC_AUDIT_REQUIREMENTS = [
    "Mention the HACCP team leader level 4 certificate (Food Safety & HACCP) from the Public Health Program.",
    "Mention the HACCP team member level 3 certificate (HACCP) and Food Safety level 2 from the Public Health Program.",
    "Mention the qualification of Food Handlers for Food Safety Level 1 / Food Safety Level 2 from the Public Health Program.",
    "Details of final approval to start the activity of the food establishment from the Public Health Department.",
    "Is the facility layout approved by the Public Health Department?",
    "Does the facility layout match the existing flows within the flowcharts in the HACCP plan?",
    "Is there any high-risk non-conformity affecting the safety of food?\nIf yes, mention the non-conformity details.\nIn case of yes, BSCIC Certifications will send the audit report and details of the case of non-conformity to the Public Health Department.",
]

FOOD_STAGE2_READINESS = [
    "Employees & Shifts and Confirm FSMS & HACCP Process Complexity",
    "B059 Questionnaire Validation and its Risk Category",
    "No. of HACCP Plans",
    "Provide details of activities and processes that take place during other/night shift working",
    "Any significant concerns or changes which would lead to postponement or cancellation of stage 2",
    "Provide detail of levels of controls established by the organization (in case of multisite clients)",
    "Decide temporary sites in consent with client for onsite validation",
    "Review of the Audit Programme listed in B019 Auditor Allocation of Central Function\n\nIf there are any deviations in Audit Programme w.r.t. Sampling of Sites in Multi site organization, then please specify the same here (specific to multi-site clients)",
    "Suitability of Registration Audit (F&H SMS Stage 2) Auditor days Allocation and review of any justification if required",
    "Organization's Readiness for Registration Audit (Stage 2) and Time scale for onsite conduct.",
    "Other Additional Comments/Notes to indicate Intent of the Stage 2 Audit",
]

MDQMS_QMS_AUDIT_TRAIL = [
    {
        "mdqms": "Please use the Plan - Do - Check - Act approach and cover the process approach including the Inputs, activities, resources, outputs, verification and improvements",
        "qms": "",
    },
    {"mdqms": "1. Scope", "qms": "1 Scope\n4.3 Determining the scope of the quality management system"},
    {"mdqms": "4. Quality Management system", "qms": "4 Context of the organization\n4.1 Understanding the organization and its context\n4.2 Understanding the needs and expectations of interested parties\n4.4 Quality management system and its processes"},
    {"mdqms": "4.1 General Requirements", "qms": "4.4 Quality management system and its processes\n8.4 Control of externally provided processes, products and services"},
    {"mdqms": "4.2 Documentation requirements\n4.2.1 General", "qms": "7.5 Documented information\n7.5.1 General"},
    {"mdqms": "4.2.2. Quality Manual", "qms": "4.3 Determining the scope of the quality management system\n4.4 Quality management system and its processes"},
    {"mdqms": "4.2.3 Medical device file", "qms": "No equivalent clause"},
    {"mdqms": "4.2.4 Control of documents\n4.2.5 Control of records", "qms": "7.5.2 Creating and updating\n7.5.3 Control of documented information"},
    {"mdqms": "5 Management responsibility", "qms": "5 Leadership"},
    {"mdqms": "5.1 Management commitment", "qms": "5.1 Leadership and commitment\n5.1.1 General"},
    {"mdqms": "5.2 Customer focus", "qms": "5.1.2 Customer focus"},
    {"mdqms": "5.3 Quality policy", "qms": "5.2 Policy\n5.2.1 Establishing the quality policy\n5.2.2 Communicating the quality policy"},
    {"mdqms": "5.4 Planning", "qms": "6 Planning"},
    {"mdqms": "5.4.1 Quality objectives", "qms": "6.2 Quality objectives and planning to achieve them"},
    {"mdqms": "5.4.2 Quality management system planning", "qms": "6 Planning\n6.1 Actions to address risks and opportunities\n6.3 Planning of changes"},
    {"mdqms": "5.5 Responsibility, authority and communication", "qms": "5 Leadership"},
    {"mdqms": "5.5.1 Responsibility and authority", "qms": "5.3 Organizational roles, responsibilities and authorities"},
    {"mdqms": "5.5.2 Management representative", "qms": "5.3 Organizational roles, responsibilities and authorities"},
    {"mdqms": "5.5.3 Internal communication", "qms": "7.4 Communication"},
    {"mdqms": "5.6 Management review\n5.6.1 General\n5.6.2 Review input\n5.6.3 Review output", "qms": "9.3 Management review\n9.3.1 General\n9.3.2 Management review inputs\n9.3.3 Management review outputs"},
    {"mdqms": "6 Resource management", "qms": "7 Support\n7.1 Resources"},
    {"mdqms": "6.1 Provision of resources", "qms": "7.1.1 General\n7.1.2 People"},
    {"mdqms": "6.2 Human resources", "qms": "7.2 Competence\n7.3 Awareness\n7.1.6 Organizational Knowledge"},
    {"mdqms": "6.3 Infrastructure", "qms": "7.1.3 Infrastructure"},
    {"mdqms": "6.4 Work environment and contamination Control", "qms": "7.1.4 Environment for the operation of processes"},
    {"mdqms": "7 Product realization", "qms": "8 Operation"},
    {"mdqms": "7.1 Planning of product realization", "qms": "8.1 Operational planning and control"},
    {"mdqms": "7.2 Customer-related processes", "qms": "8.2 Requirements for products and services"},
    {"mdqms": "7.2.1 Determination of requirements related to product", "qms": "8.2.2 Determining the requirements for products and services"},
    {"mdqms": "7.2.2 Review of requirements related to product", "qms": "8.2.3 Review of the requirements for products and services\n8.2.4 Changes to requirements for products and services"},
    {"mdqms": "7.2.3 Communication", "qms": "8.2.1 Customer communication"},
    {"mdqms": "7.3 Design and development\n7.3.1 General\n7.3.2 Design and development planning\n7.3.3 Design and development inputs\n7.3.4 Design and development outputs\n7.3.5 Design and development review\n7.3.6 Design and development verification\n7.3.7 Design and development validation\n7.3.8 Design and development transfer\n7.3.9 Control of design and development changes\n7.3.10 Design and development files", "qms": "8.3 Design and development of products and services\n8.3.1 General\n8.3.2 Design and development planning\n8.3.3 Design and development inputs\n8.3.4 Design and development controls\n8.3.5 Design and development outputs\n8.3.6 Design and development changes\n8.5.6 Control of changes\n7.5.3 Control of documented information"},
    {"mdqms": "7.4 Purchasing\n7.4.1 Purchasing process\n7.4.2 Purchasing information\n7.4.3 Verification of purchased product", "qms": "8.4 Control of externally provided processes, products and services\n8.4.1 General\n8.4.2 Type and extent of control\n8.4.3 Information for external providers\n8.4.2 Type and extent of control\n8.6 Release of products and services"},
    {"mdqms": "7.5 Production and service provision", "qms": "8.5 Production and service provision"},
    {"mdqms": "7.5.1 Control of production and service provision", "qms": "8.5.1 Control of production and service provision"},
    {"mdqms": "7.5.2 Cleanliness of product", "qms": "No equivalent clause"},
    {"mdqms": "7.5.3 Installation activities", "qms": "No equivalent clause"},
    {"mdqms": "7.5.4 Servicing activities", "qms": "No equivalent clause"},
    {"mdqms": "7.5.5 Particular requirements for sterile medical devices", "qms": "No equivalent clause"},
    {"mdqms": "7.5.6 Validation of processes for production and service provision", "qms": "8.5.1 Control of production and service provision"},
    {"mdqms": "7.5.7 Particular requirements for validation of processes for sterilization and sterile barrier system", "qms": "No equivalent clause"},
    {"mdqms": "7.5.8 Identification\n7.5.9 Traceability", "qms": "8.5.2 Identification and traceability"},
    {"mdqms": "7.5.10 Customer property", "qms": "8.5.3 Property belonging to customers or external providers"},
    {"mdqms": "7.5.11 Preservation of product", "qms": "8.5.4 Preservation"},
    {"mdqms": "7.6 Control of monitoring and measuring equipment", "qms": "7.1.5 Monitoring and measuring resources\n7.1.5.2 Measurement traceability"},
    {"mdqms": "8 Measurement, analysis and improvement\n8.1 General\n8.2 Monitoring and measurement", "qms": "9 Performance evaluation\n9.1 Monitoring, measurement, analysis and evaluation\n9.1.1 General"},
    {"mdqms": "8.2.1 Feedback\n8.2.2 Complaint handling", "qms": "8.5.5 Post-delivery activities\n9.1.2 Customer satisfaction"},
    {"mdqms": "8.2.3 Reporting to regulatory authorities", "qms": "8.5.5 Post-delivery activities"},
    {"mdqms": "8.2.4 Internal audit", "qms": "9.2 Internal audit"},
    {"mdqms": "8.2.5 Monitoring and measurement of processes", "qms": "9.1.1 General"},
    {"mdqms": "8.2.6 Monitoring and measurement of product", "qms": "8.6 Release of products and services"},
    {"mdqms": "8.3 Control of nonconforming product\n8.3.1 General\n8.3.2 Actions in response to nonconforming product detected before delivery\n8.3.3 Actions in response to nonconforming product detected after delivery", "qms": "8.7 Control of nonconforming outputs\n10.2 Nonconformity and corrective action"},
    {"mdqms": "8.4 Analysis of data", "qms": "9.1.3 Analysis and evaluation"},
    {"mdqms": "8.5 Improvement\n8.5.1 General", "qms": "10 Improvement\n10.1 General\n10.3 Continual improvement"},
    {"mdqms": "8.5.2 Corrective action", "qms": "10.2 Nonconformity and corrective action"},
    {"mdqms": "8.5.3 Preventive action", "qms": "6.1 Actions to address risks and opportunities\n10.1 General\n10.3 Continual improvement"},
    {"mdqms": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences", "qms": ""},
    {"mdqms": "Any applicable legal requirement for the management System.", "qms": ""},
]

QMS_CLAUSES = [
    {"type": "section", "title": "5 Leadership"},
    {"type": "requirement", "requirement": "5.1.2 Customer focus"},
    {"type": "section", "title": "6 Planning"},
    {"type": "requirement", "requirement": "6.3 Planning of changes"},
    {"type": "section", "title": "7 Support"},
    {"type": "requirement", "requirement": "7.1.2 People\n7.1.3 Infrastructure\n7.1.4 Environment for the operation of processes\n7.1.5 Monitoring and measuring resources\n7.1.5.2 Measurement traceability\n7.1.6 Organizational knowledge"},
    {"type": "section", "title": "8 Operation"},
    {"type": "requirement", "requirement": "8.2 Requirements for products and services\n8.2.1 Customer communication\n8.2.2 Determining the requirements for products and services\n8.2.3 Review of the requirements for products and services\n8.2.4 Changes to requirements for products and services"},
    {"type": "requirement", "requirement": "8.3 Design and development of products and services\n8.3.1 General\n8.3.2 Design and development planning\n8.3.3 Design and development inputs\n8.3.4 Design and development controls\n8.3.5 Design and development outputs\n8.3.6 Design and development changes"},
    {"type": "requirement", "requirement": "8.4 Control of externally provided processes, products and services\n8.4.1 General\n8.4.2 Type and extent of control\n8.4.3 Information for external providers"},
    {"type": "requirement", "requirement": "8.5 Production and service provision\n8.5.1 Control of production and service provision\n8.5.2 Identification and traceability\n8.5.3 Property belonging to customers or external providers\n8.5.4 Preservation\n8.5.5 Post-delivery activities\n8.5.6 Control of changes"},
    {"type": "requirement", "requirement": "8.6 Release of products and services\n8.7 Control of nonconforming outputs"},
    {"type": "section", "title": "9 Performance evaluation"},
    {"type": "requirement", "requirement": "9.1.2 Customer satisfaction\n9.1.3 Analysis and evaluation"},
    {"type": "requirement", "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences"},
    {"type": "requirement", "requirement": "Please use Blank B030 in case if need more space to note such Audit Evidences"},
]

IT_QMS_CLAUSES = [
    {"type": "requirement", "requirement": "5 Leadership\n5.1.1 General\n5.1.2 Customer focus"},
    {"type": "requirement", "requirement": "5.2.1 Establishing the quality policy\n5.2.2 Communicating the quality policy"},
    {"type": "requirement", "requirement": "6 Planning\n6.3 Planning of changes"},
    {
        "type": "requirement",
        "requirement": "7 Support\n7.1.1 General\n7.1.2 People\n7.1.3 Infrastructure\n7.1.4 Environment for the operation of\nprocesses\n7.1.5 Monitoring and measuring resources\n7.1.6 Organizational knowledge",
    },
    {
        "type": "requirement",
        "requirement": "8 Operation\n8.2 Requirements for products and\nservices\n8.2.1 Customer communication\n8.2.2 Determining the requirements for\nproducts and services\n8.2.3 Review of the requirements for\nproducts and services",
    },
    {"type": "requirement", "requirement": "8.2.4 Changes to requirements for\nproducts and services"},
    {
        "type": "requirement",
        "requirement": "8.3 Design and development of products\nand services\n8.3.1 General\n8.3.2 Design and development planning\n8.3.3 Design and development inputs\n8.3.4 Design and development controls\n8.3.5 Design and development outputs\n8.3.6 Design and development changes",
    },
    {
        "type": "requirement",
        "requirement": "8.4 Control of externally provided\nprocesses, products and services\n8.4.1 General\n8.4.2 Type and extent of control\n8.4.3 Information for external providers",
    },
    {
        "type": "requirement",
        "requirement": "8.5 Production and service provision\n8.5.1 Control of production and service\nprovision\n8.5.2 Identification and traceability\n8.5.3 Property belonging to customers or\nexternal providers\n8.5.4 Preservation\n8.5.5 Post-delivery activities\n8.5.6 Control of changes",
    },
    {"type": "requirement", "requirement": "8.6 Release of products and services"},
    {"type": "requirement", "requirement": "8.7 Control of nonconforming outputs"},
    {
        "type": "requirement",
        "requirement": "9 Performance evaluation\n9.1.1 General\n9.1.2 Customer satisfaction\n9.1.3 Analysis and evaluation",
    },
    {
        "type": "requirement",
        "requirement": "9.3.1 General\n9.3.2 Management review inputs\n9.3.3 Management review outputs",
    },
    {"type": "requirement", "requirement": "10 Audit of Improvement\n10.1 General"},
    {"type": "requirement", "requirement": "10.2 Nonconformity and corrective action"},
    {"type": "requirement", "requirement": "10.3 Continual improvement"},
]

IT_SMS_CLAUSES = [
    {
        "type": "requirement",
        "requirement": "5 Leadership\n5.2.1 Establishing the service\nmanagement\n5.2.2 Communicating the service\nmanagement policy",
    },
    {
        "type": "requirement",
        "requirement": "6 Planning\n6.2.1 Establish objectives\n6.2.2 Plan to achieve objectives",
    },
    {"type": "requirement", "requirement": "6.3 Plan the service management system"},
    {
        "type": "requirement",
        "requirement": "7 Support\n7.5.4 Service management system\ndocumented information",
    },
    {"type": "requirement", "requirement": "7.6 Knowledge"},
    {
        "type": "requirement",
        "requirement": "8 Operation\n8.2 Service portfolio\n8.2.1 Service delivery\n8.2.2 Plan the services\n8.2.3 Control of parties involved in the service\nlifecycle\n8.2.4 Service catalogue management\n8.2.5 Asset management\n8.2.6 Configuration management",
    },
    {
        "type": "requirement",
        "requirement": "8.3 Relationship and agreement\n8.3.1 General\n8.3.2 Business relationship management\n8.3.3 Service level management\n8.3.4 Supplier management\n8.3.4.1 Management of external suppliers\n8.3.4.2 Management of internal suppliers\nand customers acting as a supplier",
    },
    {
        "type": "requirement",
        "requirement": "8.4 Supply and demand\n8.4.1 Budgeting and accounting for services\n8.4.2 Demand management\n8.4.3 Capacity management",
    },
    {
        "type": "requirement",
        "requirement": "8.5 Service design, build and transition\n8.5.1 Change management\n8.5.1.1 Change management policy",
    },
    {
        "type": "requirement",
        "requirement": "8.5.1.2 Change management initiation\n8.5.1.3 Change management activities\n8.5.2 Service design and transition\n8.5.2.1 Plan new or changed services\n8.5.2.2 Design\n8.5.2.3 Build and transition\n8.5.3 Release and deployment management",
    },
    {
        "type": "requirement",
        "requirement": "8.6 Resolution and fulfilment\n8.6.1 Incident management\n8.6.2 Service request management\n8.6.3 Problem management",
    },
    {
        "type": "requirement",
        "requirement": "8.7 Service assurance\n8.7.1 Service availability management\n8.7.2 Service continuity management\n8.7.3 Information security management\n8.7.3.1 Information security policy\n8.7.3.2 Information security controls\n8.7.3.3 Information security incidents",
    },
    {"type": "requirement", "requirement": "9 Performance Evaluation\n9.4 Service reporting"},
    {
        "type": "requirement",
        "requirement": "10 Improvement\n10.1 Nonconformity and corrective action",
    },
    {"type": "requirement", "requirement": "10.2 Continual improvement"},
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more\nspace to note such Audit Evidence",
    },
]

IT_BCMS_CLAUSES = [
    {
        "type": "requirement",
        "requirement": "4 Context of the organization\n4.2.1 General",
    },
    {"type": "requirement", "requirement": "4.2.2 Legal and regulatory requirements"},
    {
        "type": "requirement",
        "requirement": "4.3.1 General\n4.3.2 Scope of the business continuity\nmanagement system",
    },
    {
        "type": "requirement",
        "requirement": "5 Leadership\n5.2.1 Establishing the business continuity\npolicy\n5.2.2 Communicating the business\ncontinuity policy",
    },
    {
        "type": "requirement",
        "requirement": "6 Planning\n6.1.1 Determining risks and opportunities\n6.1.2 Addressing risks and opportunities",
    },
    {
        "type": "requirement",
        "requirement": "6.2.1 Establishing business continuity\nobjectives\n6.2.2 Determining business continuity\nobjectives",
    },
    {
        "type": "requirement",
        "requirement": "8 Operation\n8.2 Business impact analysis and risk\nassessment\n8.2.1 General\n8.2.2 Business impact analysis",
    },
    {"type": "requirement", "requirement": "8.2.3 Risk assessment"},
    {
        "type": "requirement",
        "requirement": "8.3 Business continuity strategies and\nsolutions\n8.3.1 General\n8.3.2 Identification of strategies and solutions\n8.3.3 Selection of strategies and solutions\n8.3.4 Resource requirements\n8.3.5 Implementation of solutions",
    },
    {
        "type": "requirement",
        "requirement": "8.4 Business continuity plans and\nprocedures\n8.4.1 General\n8.4.2 Response structure\n8.4.3 Warning and communication\n8.4.4 Business continuity plans\n8.4.5 Recovery",
    },
    {"type": "requirement", "requirement": "8.5 Exercise programme"},
    {
        "type": "requirement",
        "requirement": "8.6 Evaluation of business continuity\ndocumentation and capabilities",
    },
    {
        "type": "requirement",
        "requirement": "9 Performance evaluation\n9.2.1 General\n9.2.2 Audit programme(s)",
    },
    {
        "type": "requirement",
        "requirement": "9.3.1 General\n9.3.2 Management review input\n9.3.3 Management review outputs",
    },
    {
        "type": "requirement",
        "requirement": "10 Improvement\n10.1 Nonconformity and corrective action",
    },
    {"type": "requirement", "requirement": "10.2 Continual improvement"},
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more\nspace to note such Audit Evidences",
    },
]

IT_ISMS_CLAUSES = [
    {
        "type": "requirement",
        "requirement": "6 Planning\n6.1.1 General\n6.1.2 Information security risk assessment\n6.1.3 Information security risk treatment",
    },
    {"type": "requirement", "requirement": "6.3 Planning of changes"},
    {"type": "requirement", "requirement": "8 Operation\n8.2 Information security risk assessment"},
    {"type": "requirement", "requirement": "8.3 Information security risk treatment"},
    {
        "type": "requirement",
        "requirement": "9 Performance evaluation\n9.2.1 General\n9.2.2 Internal audit programme",
    },
    {
        "type": "requirement",
        "requirement": "9.3.1 General\n9.3.2 Management review inputs\n9.3.3 Management review results",
    },
    {"type": "requirement", "requirement": "10.1 Continual improvement"},
    {"type": "requirement", "requirement": "10.2 Nonconformity and corrective action"},
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more\nspace to note such Audit Evidence",
    },
]

IT_AIMS_CLAUSES = [
    {
        "type": "requirement",
        "requirement": "6 Planning\n6.1.1 General\n6.1.2 AI risk assessment\n6.1.3 AI risk treatment\n6.1.4 AI system impact assessment",
    },
    {"type": "requirement", "requirement": "6.3 Planning of changes"},
    {"type": "requirement", "requirement": "8 Operation\n8.2 AI risk assessment"},
    {"type": "requirement", "requirement": "8.3 AI risk treatment"},
    {"type": "requirement", "requirement": "8.4 AI system impact assessment"},
    {
        "type": "requirement",
        "requirement": "9 Performance evaluation\n9.2.1 General\n9.2.2 Internal audit programme",
    },
    {
        "type": "requirement",
        "requirement": "9.3.1 General\n9.3.2 Management review inputs\n9.3.3 Management review results",
    },
    {"type": "requirement", "requirement": "10.1 Continual improvement"},
    {"type": "requirement", "requirement": "10.2 Nonconformity and corrective action"},
    {
        "type": "requirement",
        "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more\nspace to note such Audit Evidence",
    },
]

EMS_CLAUSES = [
    {"type": "section", "title": "6 Planning"},
    {"type": "requirement", "requirement": "6.1.2 Environmental aspects\n6.1.3 Compliance obligations\n6.1.4 Planning action"},
    {"type": "section", "title": "8 Operation"},
    {"type": "requirement", "requirement": "8.2 Emergency preparedness and response"},
    {"type": "section", "title": "9 Performance Evaluation"},
    {"type": "requirement", "requirement": "9.1.2 Evaluation of compliance"},
]

OHSMS_CLAUSES = [
    {"type": "section", "title": "5 Leadership and worker participation"},
    {"type": "requirement", "requirement": "5.4 Consultation and participation of workers"},
    {"type": "section", "title": "6 Planning"},
    {"type": "requirement", "requirement": "6.1.2 Hazard identification and Audit of risks and opportunities (HIRA)\n6.1.2.2 Audit of OH&S risks and other risks to the OH&S management system\n6.1.2.3 Audit of OH&S opportunities and other opportunities for the OH&S management system\n6.1.3 Determination of legal requirements and other requirements\n6.1.4 Planning action"},
    {"type": "section", "title": "8 Operation"},
    {"type": "requirement", "requirement": "8.1.2 Eliminating hazards and reducing OH&S risks\n8.1.3 Management of change\n8.1.4 Procurement\n8.1.4.2 Contractors\n8.1.4.3 Outsourcing"},
    {"type": "requirement", "requirement": "8.2 Emergency preparedness and response\n(Including emergency drills etc.)"},
    {"type": "requirement", "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences"},
    {"type": "requirement", "requirement": "Please add any other audit trail as planned\nPlease use Blank B030 in case if need more space to note such Audit Evidences"},
]


QEO_MD22_CLAUSE_REQUIREMENTS = [
    "legal and regulatory authorities (local, regional, national or international)",
    "Parent organizations",
    "Suppliers, contractors and subcontractors",
    "Workers' organizations (trade unions) and employers' organizations,",
    "Owners, shareholders, clients, visitors, relatives of workers, local community and neighbours of the organization and the general public,",
    "customers, medical and other community services, media, academia, business associations and non-governmental organizations (NGOs)",
    "occupational health and safety organizations and occupational safety and healthcare professionals (for example doctors and nurses)",
]


def _decimal_or_none(value):
    if value in (None, ""):
        return None
    try:
        return Decimal(str(value))
    except (InvalidOperation, TypeError):
        return None


def _sanitize_evidence_images(value):
    try:
        images = json.loads(value or "[]") if isinstance(value, str) else value
    except (TypeError, ValueError):
        images = []
    if not isinstance(images, list):
        return "[]"

    sanitized = []
    for image in images:
        if not isinstance(image, dict):
            continue
        data_url = image.get("dataUrl") or ""
        image_type = image.get("type") or ""
        if not isinstance(data_url, str) or not data_url.startswith("data:image/"):
            continue
        if not isinstance(image_type, str) or not image_type.startswith("image/"):
            continue

        encoded = data_url.split(",", 1)[1] if "," in data_url else ""
        estimated_size = int((len(encoded) * 3) / 4) if encoded else 0
        declared_size = image.get("size") if isinstance(image.get("size"), int) else estimated_size
        if declared_size > B030_EVIDENCE_MAX_BYTES or estimated_size > B030_EVIDENCE_MAX_BYTES:
            continue

        sanitized.append({
            "name": "Evidence photo",
            "type": image_type,
            "size": declared_size,
            "dataUrl": data_url,
        })
    return json.dumps(sanitized)


def _evidence_images_for_display(value):
    try:
        images = json.loads(value or "[]") if isinstance(value, str) else value
    except (TypeError, ValueError):
        images = []
    if not isinstance(images, list):
        return []
    return [
        image
        for image in images
        if isinstance(image, dict)
        and isinstance(image.get("dataUrl"), str)
        and image.get("dataUrl", "").startswith("data:image/")
    ]


def _rows_with_evidence_for_display(rows):
    prepared = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        item = dict(row)
        item["evidence_images_list"] = _evidence_images_for_display(item.get("evidence_images"))
        prepared.append(item)
    return prepared


def _split_stage1_objective_text(value):
    lines = [line.strip() for line in (value or "").splitlines() if line.strip()]
    intro = ""
    points = []
    for line in lines:
        cleaned = line.lstrip("-").strip()
        if cleaned in ("For Stage 1 Audit:", "For Stage 1 Audit"):
            continue
        if cleaned.startswith("Is to evaluate the effectiveness"):
            intro = cleaned
        else:
            points.append(cleaned)
    return {"intro": intro, "points": points}


def _split_stage1_criteria_text(value):
    points = []
    for line in (value or "").splitlines():
        cleaned = line.strip().lstrip("-").strip()
        if cleaned and cleaned not in ("For Stage 1 Audit:", "For Stage 1 Audit"):
            points.append(cleaned)
    return points


STAGE2_OBJECTIVE_DEFAULTS = {
    "stage2": False,
    "surveillance": False,
    "recertification": False,
    "lifting_suspension": False,
}


STAGE2_LOGO_MARK_REQUIREMENTS = [
    "Use of BSCIC Logo as per form B026",
    "Use of NABCB Mark as per form B055",
    "Use of JAS-ANZ Mark as per form B056",
    "Use of EIAC Mark as per form B061",
    "Please verify the website / newsletter if applicable for information related certification",
    "Any other relevant information (e.g., public information, comments on the audit report from the client)",
    "Any significant change that affects the management system of the client since the last audit took place",
    "Any other matter assessed",
    "Any other matter unresolved",
]


STAGE2_SA_PROGRAMME_FUNCTIONS = [
    "Site Tour",
    "Audit Of Leadership",
    "Audit Of A Resource Assigned By Top Management, The Responsibility And Authority For 5.3 (A) & (B)",
    "Audit Of Risk and Opportunities",
    "Food Safety Legal Compliance",
    "Supplier Management / Purchasing / Storage / Warehousing",
    "Transport / Distribution processes",
    "Audit Of Food/Feed Production (Processing) / Service Provision (Retailing/Catering) / Plant Utility Management / Verification Of Product / Services Related Processes",
    "Training (HR)",
    "Shift 1 (if applicable)",
    "Shift 2 (if applicable)",
    "Shift 3 / Night Shift (if applicable)",
    "Management system at temporary sites (if applicable)",
    "Multiple Sites (if applicable)",
    "Management Review",
    "FSMS Documents & Changes",
    "Internal Audits",
    "Objectives and Targets",
    "Hazard identification and Audit of controls",
    "Sampling of multiple sites (if applicable)",
    "Complaints Management",
    "Previous NCR & Corrective Actions",
    "Use of BSCIC Logo & Marks",
    "Re-Audit (Tick)",
]

MDQMS_STAGE2_SA_PROGRAMME_FUNCTIONS = [
    "Statutory /Regulatory / Technological /Other Requirements",
    "MD-QMS Questionnaires (B073)/ Internal audit records/ Management review meetings' records",
    "Leadership/ QMD Policies/ QMD Objectives and planning action",
    "Risk and Opportunities",
    "Roles, responsibility and authority",
    "Requirements for Products and Services (Customer Related Processes)",
    "Procurement and supplier evaluation",
    "Control of Externally Provided Processes, Products and Services (Supplier, Storage & Delivery Related) and Outsource processes",
    "Production and/or Service Provision",
    "Design and development",
    "Verification and validation of products",
    "Identification of Traceability and mock recall of the products and services",
    "Review of Performance indicators/ KPI",
    "Performance Evaluation / Monitoring and Measuring Resources/ Inspection Records /Calibration and Maintenance Records/ outsourced processes",
    "HR Related Processes/interview of Personnel/ Training records",
    "Shift 1 (if applicable)",
    "Shift 2 (if applicable)",
    "Shift 3 /Night Shift (if applicable)",
    "Management system at temporary sites (if applicable)",
    "Multiple Sites (if applicable)",
    "QMS & MD-QMS Documented Information & Changes",
    "Management Review",
    "Internal Audits",
    "Objectives and Targets",
    "Complaints Management",
    "Previous NCR & Corrective Actions",
    "Use of BSCIC Logo & Marks",
    "Re-Audit (Tick \u221a)",
]

STAGE2_QEO_SA_PROGRAMME_FUNCTIONS = [
    "Statutory /Regulatory / Technological /Other Requirements",
    "EMS & OHSMS Questionnaires (B058 & B060)/ Internal audit records/ Management review meetings' records",
    "Leadership/ QE&O Policies/ QE&O Objectives and planning action",
    "Risk and Opportunities/Environmental Aspect and Impact/ HIRA",
    "Consultation and Participation of Worker/ Roles, responsibility and authority",
    "Requirements for Products and Services (Customer Related Processes)",
    "Procurement and supplier evaluation",
    "Control of Externally Provided Processes, Products and Services (Supplier, Storage & Delivery Related) and Outsource processes",
    "Waste management system of organization/Life Cycle of Perspective",
    "Production and/or Service Provision",
    "Design and development",
    "Emergency preparedness and response/ Mock drill",
    "Verification and validation of products",
    "Identification of Traceability and mock recall of the products and services",
    "Review of Environment Performance indicators",
    "Performance Evaluation / Monitoring and Measuring Resources/ Inspection Records /Calibration and Maintenance Records/ outsourced processes",
    "HR Related Processes/interview of Personnel/ Training records",
    "Audit of Clause G.4.1.2 of IAF MD22 (Only for OHSMS)",
    "Shift 1 (if applicable)",
    "Shift 2 (if applicable)",
    "Shift 3 /Night Shift (if applicable)",
    "Management system at temporary sites (if applicable)",
    "Multiple Sites (if applicable)",
    "Management Review",
    "QMS, EMS and OHSMS Documents & Changes",
    "Internal Audits",
    "Objectives and Targets",
    "Complaints Management",
    "Previous NCR & Corrective Actions",
    "Use of BSCIC Logo & Marks",
    "Re-Audit (Tick √)",
]


STAGE2_QEO_RECERTIFICATION_REQUIREMENTS = [
    "If REA requires a Stage 1, then verify the Stage 1 findings",
    "Confirm suitability of Management System Documentation of Organization",
    "A summary of previous Audit reports and NCRs analysis",
    "BSCIC Client Management, Complaints or Feedback from the Organization towards BSCIC or its people",
    "Any Invoicing Issues",
    "Summary of Timely Audits within the Certification Cycle",
    "Confirm Suitability of Present Scope of Registration",
    "The effectiveness of the management system with regard to internal and external changes and its continued relevance and applicability to the scope of certification",
    "Commitment to maintain the effectiveness and improvement of the management system",
    "Effectiveness with regard to achieving the certified client's objectives and the intended results",
    "In case a major NCR is identified during REA, the organization has sufficient time to implement and complete CA prior to expiry",
]


MDQMS_RECERTIFICATION_REQUIREMENTS = [
    "If REA requires a Stage 1, then verify the Stage 1 findings",
    "Confirm suitability of MDQMS and QMS Documentation of Organization",
    "A summary of previous Audit reports and NCRs analysis",
    "BSCIC Client Management, Complaints or Feedback from the Organization towards BSCIC or its people",
    "Any Invoicing Issues",
    "Summary of Timely Audits within the Certification Cycle",
    "Confirm Suitability of Present Scope of Registration",
    "effectiveness with regard to internal and external changes and its continued relevance and applicability to the scope of certification",
    "Commitment to maintain the effectiveness and improvement of the management system",
    "Effectiveness with regard to achieving the certified client's objectives and the intended results",
    "In case if a major NCR is identified during REA, the organization has sufficient time to implement and complete CA prior to expiry",
]


def _stage2_sa_programme_defaults(functions=None):
    functions = functions or STAGE2_SA_PROGRAMME_FUNCTIONS
    return [
        {
            "function": item,
            "sa1_planned": True,
            "sa1_actual": False,
            "sa2_planned": True,
            "sa2_actual": False,
            "recert_planned": True,
            "recert_actual": False,
        }
        for item in functions
    ]


def _stage2_sa_programme_for_form(report, functions=None, qeo=False):
    saved_rows = getattr(report, "surveillance_programme", None) if report else []
    if qeo:
        saved_by_function = {
            (row.get("function") or row.get("activity") or ""): row
            for row in (saved_rows or [])
            if isinstance(row, dict)
        }
        rows = []
        for default_row in _stage2_sa_programme_defaults(STAGE2_QEO_SA_PROGRAMME_FUNCTIONS):
            saved = saved_by_function.get(default_row["function"], {})
            rows.append({
                "function": default_row["function"],
                "sa1_planned": bool(saved.get("sa1_planned", False)),
                "sa1_actual": bool(saved.get("sa1_actual", False)),
                "sa2_planned": bool(saved.get("sa2_planned", False)),
                "sa2_actual": bool(saved.get("sa2_actual", False)),
                "recert_planned": bool(saved.get("recert_planned", False)),
                "recert_actual": bool(saved.get("recert_actual", False)),
            })
        return rows

    if saved_rows:
        rows = []
        for row in saved_rows:
            if not isinstance(row, dict):
                continue
            function = row.get("function") or row.get("activity") or ""
            if function == "Functions / Areas / Site":
                continue
            rows.append({
                "function": function,
                "sa1_planned": bool(row.get("sa1_planned")),
                "sa1_actual": bool(row.get("sa1_actual")),
                "sa2_planned": bool(row.get("sa2_planned")),
                "sa2_actual": bool(row.get("sa2_actual")),
                "recert_planned": bool(row.get("recert_planned")),
                "recert_actual": bool(row.get("recert_actual")),
            })
        if rows:
            return rows
    return _stage2_sa_programme_defaults(functions=functions)


def _stage2_qeo_recertification_rows(report):
    saved_rows = getattr(report, "recertification_review", None) if report else []
    saved_by_item = {
        (row.get("item") or ""): row
        for row in (saved_rows or [])
        if isinstance(row, dict)
    }
    return [
        {
            "item": item,
            "notes": (saved_by_item.get(item, {}) or {}).get("notes") or "",
        }
        for item in STAGE2_QEO_RECERTIFICATION_REQUIREMENTS
    ]


def _stage2_sa_programme_from_post(post):
    functions = post.getlist("sa_programme_function[]")
    rows = []
    for index, function in enumerate(functions):
        function = (function or "").strip()
        if not function:
            continue
        rows.append({
            "function": function,
            "sa1_planned": post.get(f"sa1_planned_{index}") == "on",
            "sa1_actual": post.get(f"sa1_actual_{index}") == "on",
            "sa2_planned": post.get(f"sa2_planned_{index}") == "on",
            "sa2_actual": post.get(f"sa2_actual_{index}") == "on",
            "recert_planned": post.get(f"recert_planned_{index}") == "on",
            "recert_actual": post.get(f"recert_actual_{index}") == "on",
        })
    return rows


def _stage2_objectives_for_form(report):
    if not report or report.report_variant != "stage_2":
        return dict(STAGE2_OBJECTIVE_DEFAULTS)
    try:
        values = json.loads(report.audit_objective or "{}")
    except (TypeError, ValueError):
        values = {}
    if not isinstance(values, dict):
        values = {}
    return {
        key: bool(values.get(key, default))
        for key, default in STAGE2_OBJECTIVE_DEFAULTS.items()
    }


def _stage2_objectives_from_post(post):
    selected = set(post.getlist("stage2_objectives"))
    return {
        key: key in selected
        for key in STAGE2_OBJECTIVE_DEFAULTS
    }


def _rows_from_lists(post, keys):
    values = [post.getlist(key) for key in keys]
    total = max((len(item) for item in values), default=0)
    rows = []
    for index in range(total):
        row = {}
        has_value = False
        for key, items in zip(keys, values):
            value = items[index].strip() if index < len(items) and isinstance(items[index], str) else (items[index] if index < len(items) else "")
            row[key] = value
            has_value = has_value or bool(value)
        if has_value:
            rows.append(row)
    return rows


def _rows_from_stage2_lists(post, field_map):
    values = [post.getlist(post_key) for post_key, _ in field_map]
    total = max((len(item) for item in values), default=0)
    rows = []
    for index in range(total):
        row = {}
        has_value = False
        for (post_key, clean_key), items in zip(field_map, values):
            value = items[index].strip() if index < len(items) and isinstance(items[index], str) else (items[index] if index < len(items) else "")
            row[clean_key] = value
            has_value = has_value or bool(value)
        if has_value:
            rows.append(row)
    return rows


def _food_clause_rows(post, prefix):
    rows = []
    requirements = post.getlist(f"{prefix}_requirement[]")
    secondary_requirements = post.getlist(f"{prefix}_secondary_requirement[]")
    sections = post.getlist(f"{prefix}_section[]")
    notes = post.getlist(f"{prefix}_notes[]")
    images = post.getlist(f"{prefix}_images[]")
    results = post.getlist(f"{prefix}_result[]")
    total = max(len(requirements), len(secondary_requirements), len(sections), len(notes), len(images), len(results))
    for index in range(total):
        row = {
            "section": _normalize_requirement_key(sections[index]) if index < len(sections) else "",
            "requirement": _normalize_requirement_key(requirements[index]) if index < len(requirements) else "",
            "secondary_requirement": _normalize_requirement_key(secondary_requirements[index]) if index < len(secondary_requirements) else "",
            "auditor_notes": notes[index] if index < len(notes) else "",
            "evidence_images": _sanitize_evidence_images(images[index] if index < len(images) else "[]"),
            "result": results[index] if index < len(results) else "",
        }
        if any(row.values()):
            rows.append(row)
    return rows


def _qeo_clause_rows(post, prefix):
    rows = []
    requirements = post.getlist(f"{prefix}_requirement[]")
    notes = post.getlist(f"{prefix}_notes[]")
    images = post.getlist(f"{prefix}_images[]")
    results = post.getlist(f"{prefix}_result[]")
    total = max(len(requirements), len(notes), len(images), len(results))
    for index in range(total):
        row = {
            "requirement": _normalize_requirement_key(requirements[index]) if index < len(requirements) else "",
            "auditor_notes": notes[index] if index < len(notes) else "",
            "evidence_images": _sanitize_evidence_images(images[index] if index < len(images) else "[]"),
            "result": results[index] if index < len(results) else "",
        }
        if row["requirement"] or row["auditor_notes"] or row["evidence_images"] != "[]" or row["result"]:
            rows.append(row)
    return rows


def _food_readiness_rows(post):
    rows = []
    requirements = post.getlist("food_readiness_requirement[]")
    notes = post.getlist("food_readiness_notes[]")
    total = max(len(requirements), len(notes))
    for index in range(total):
        row = {
            "requirement": _normalize_requirement_key(requirements[index]) if index < len(requirements) else "",
            "notes": notes[index] if index < len(notes) else "",
        }
        if any(row.values()):
            rows.append(row)
    return rows


def _normalize_requirement_key(value):
    """Normalize a requirement string for lookup comparison.
    
    HTML hidden inputs with multi-line values may have their line endings
    normalized (\n -> \r\n or vice-versa) by browsers during form submission.
    This normalizes both sides so that lookups always succeed regardless
    of how the value was round-tripped through the form.
    """
    if not value:
        return ""
    # Normalize \r\n and \r to \n, then strip
    return value.replace("\r\n", "\n").replace("\r", "\n").strip()


def _rows_with_saved_notes(requirements, saved_rows):
    # Build a normalized-key lookup so that multi-line strings match even if
    # line endings were altered during form submission.
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        raw_key = row.get("requirement") or ""
        normalized_key = _normalize_requirement_key(raw_key)
        saved_by_requirement[normalized_key] = row
        # Also store with the original (un-normalized) key as a fallback
        if raw_key and raw_key != normalized_key:
            saved_by_requirement.setdefault(raw_key, row)

    rows = []
    for requirement in requirements:
        # requirement can be a plain string or a dict (e.g. COMMON_AUDIT_TRAIL entries)
        if isinstance(requirement, dict):
            req_key = requirement.get("requirement") or requirement.get("title") or ""
            req_type = requirement.get("type", "requirement")
        else:
            req_key = requirement
            req_type = "requirement"

        # Try normalized key first, then exact key
        normalized_req_key = _normalize_requirement_key(req_key)
        saved = saved_by_requirement.get(normalized_req_key) or saved_by_requirement.get(req_key) or {}
        row = {
            "type": req_type,
            "requirement": req_key,
            "auditor_notes": saved.get("auditor_notes") or saved.get("notes") or "",
            "evidence_images": saved.get("evidence_images") or "[]",
            "result": saved.get("result") or "",
        }
        if req_type == "section":
            row["title"] = requirement.get("title") or ""
        rows.append(row)
    return rows


def _mdqms_qms_rows_for_form(report):
    saved_rows = getattr(report, "audit_trail_qms", None) if report else []
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        saved_by_requirement[_normalize_requirement_key(row.get("requirement") or "")] = row

    rows = []
    for item in MDQMS_QMS_AUDIT_TRAIL:
        mdqms = item.get("mdqms") or ""
        qms = item.get("qms") or ""
        requirement = f"MDQMS:\n{mdqms}\n\nQMS:\n{qms}".strip()
        saved = saved_by_requirement.get(_normalize_requirement_key(requirement)) or {}
        rows.append({
            "mdqms": mdqms,
            "qms": qms,
            "requirement": requirement,
            "auditor_notes": saved.get("auditor_notes") or saved.get("notes") or "",
            "evidence_images": saved.get("evidence_images") or "[]",
            "result": saved.get("result") or "",
        })
    return rows


def _food_common_rows_for_form(report):
    saved_rows = getattr(report, "food_common_clause_audit", None) if report else []
    # Build normalized tuple-key lookup for multi-line ISO/HACCP clause strings
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        norm_key = (
            _normalize_requirement_key(row.get("section") or ""),
            _normalize_requirement_key(row.get("requirement") or ""),
            _normalize_requirement_key(row.get("secondary_requirement") or ""),
        )
        saved_by_requirement[norm_key] = row
        # Also store with raw keys as fallback
        raw_key = (
            row.get("section") or "",
            row.get("requirement") or "",
            row.get("secondary_requirement") or "",
        )
        if raw_key != norm_key:
            saved_by_requirement.setdefault(raw_key, row)
    rows = []
    for row in FOOD_COMMON_CLAUSES:
        norm_lookup = (
            _normalize_requirement_key(row.get("section") or ""),
            _normalize_requirement_key(row.get("iso") or ""),
            _normalize_requirement_key(row.get("haccp") or ""),
        )
        raw_lookup = (row.get("section") or "", row.get("iso") or "", row.get("haccp") or "")
        saved = saved_by_requirement.get(norm_lookup) or saved_by_requirement.get(raw_lookup) or {}
        prepared = dict(row)
        prepared["auditor_notes"] = saved.get("auditor_notes") or ""
        prepared["evidence_images"] = saved.get("evidence_images") or "[]"
        prepared["result"] = saved.get("result") or ""
        rows.append(prepared)
    return rows


def _readiness_rows_for_form(report):
    saved_rows = getattr(report, "food_stage2_readiness", None) if report else []
    # Build normalized-key lookup to handle any line-ending differences
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        raw_key = row.get("requirement") or ""
        saved_by_requirement[_normalize_requirement_key(raw_key)] = row
        if raw_key:
            saved_by_requirement.setdefault(raw_key, row)
    rows = []
    for requirement in FOOD_STAGE2_READINESS:
        norm_key = _normalize_requirement_key(requirement)
        saved = saved_by_requirement.get(norm_key) or saved_by_requirement.get(requirement) or {}
        rows.append({
            "requirement": requirement,
            "notes": saved.get("notes") or "",
        })
    return rows


def _qeo_md22_rows_for_form(report):
    saved_rows = getattr(report, "interested_party_interviews", None) if report else []
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        raw_key = row.get("requirement") or ""
        saved_by_requirement[_normalize_requirement_key(raw_key)] = row
        if raw_key:
            saved_by_requirement.setdefault(raw_key, row)
    rows = []
    for requirement in QEO_MD22_CLAUSE_REQUIREMENTS:
        saved = saved_by_requirement.get(_normalize_requirement_key(requirement)) or saved_by_requirement.get(requirement) or {}
        rows.append({
            "requirement": requirement,
            "notes": saved.get("notes") or saved.get("auditor_notes") or "",
        })
    return rows


def _food_specific_rows_for_form(report):
    saved_rows = getattr(report, "food_specific_audit", None) if report else []
    saved_by_requirement = {}
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        raw_key = row.get("requirement") or ""
        saved_by_requirement[_normalize_requirement_key(raw_key)] = row
        if raw_key:
            saved_by_requirement.setdefault(raw_key, row)

    rows = []
    for requirement in FOOD_SPECIFIC_AUDIT_REQUIREMENTS:
        normalized = _normalize_requirement_key(requirement)
        saved = saved_by_requirement.get(normalized) or saved_by_requirement.get(requirement) or {}
        evidence_images = saved.get("evidence_images") or "[]"
        rows.append({
            "requirement": requirement,
            "auditor_notes": saved.get("auditor_notes") or saved.get("notes") or "",
            "evidence_images": evidence_images,
            "evidence_images_list": _evidence_images_for_display(evidence_images),
        })
    return rows


def _food_specific_rows_from_post(post):
    rows = []
    requirements = post.getlist("food_specific_requirement[]")
    notes = post.getlist("food_specific_notes[]")
    images = post.getlist("food_specific_images[]")
    total = max(len(requirements), len(notes), len(images))
    for index in range(total):
        requirement = _normalize_requirement_key(requirements[index]) if index < len(requirements) else ""
        note = notes[index] if index < len(notes) else ""
        evidence_images = _sanitize_evidence_images(images[index] if index < len(images) else "[]")
        if note.strip() or evidence_images != "[]":
            rows.append({
                "requirement": requirement,
                "auditor_notes": note,
                "evidence_images": evidence_images,
            })
    return rows


def _stage2_rows_for_form(report, field_name, defaults):
    saved_rows = getattr(report, field_name, None) if report else []
    rows = []
    for row in (saved_rows or []):
        if not isinstance(row, dict):
            continue
        rows.append({
            str(key).replace("[]", ""): value
            for key, value in row.items()
        })
    return rows or defaults


def _stage2_fixed_logo_mark_rows(report):
    saved_rows = getattr(report, "logo_mark_verification", None) if report else []
    saved_by_item = {
        (row.get("item") or ""): row
        for row in (saved_rows or [])
        if isinstance(row, dict)
    }
    rows = []
    for item in STAGE2_LOGO_MARK_REQUIREMENTS:
        saved = saved_by_item.get(item, {})
        rows.append({
            "item": item,
            "status": saved.get("status") or "",
            "notes": saved.get("notes") or "",
        })
    return rows


def _integration_rows_for_form(report):
    saved_rows = getattr(report, "integration_confirmation", None) if report else []
    saved_by_point = {
        (row.get("point") or ""): row
        for row in (saved_rows or [])
        if isinstance(row, dict)
    }
    rows = []
    for point in INTEGRATION_POINTS:
        saved = saved_by_point.get(point, {})
        rows.append({"point": point, "rating": saved.get("rating") or ""})
    return rows


def _location_rows_for_form(report):
    rows = []
    for row in (getattr(report, "location_activities", None) or []):
        if not isinstance(row, dict):
            continue
        rows.append({
            "name": row.get("location_name[]") or row.get("location_name") or "",
            "activity": row.get("location_activity[]") or row.get("location_activity") or "",
        })
    return rows


def _flatten_standard_values(value):
    if not value:
        return []
    if isinstance(value, str):
        return [part.strip() for part in value.split(",") if part.strip()]
    if isinstance(value, dict):
        values = []
        for key in ("Standard", "standard", "name", "code", "standardName"):
            if value.get(key):
                values.extend(_flatten_standard_values(value.get(key)))
        return values
    if isinstance(value, (list, tuple)):
        values = []
        for item in value:
            values.extend(_flatten_standard_values(item))
        return values
    return [str(value).strip()] if str(value).strip() else []


def _format_standard(value):
    values = []
    seen = set()
    for item in _flatten_standard_values(value):
        normalized = item.strip()
        key = normalized.lower()
        if normalized and key not in seen:
            values.append(normalized)
            seen.add(key)
    return ", ".join(values)


def _b001_standard_for_plan(plan):
    company_name = (getattr(plan, "company_name", "") or "").strip()
    if not company_name:
        return _format_standard(getattr(plan, "ms_standards", ""))

    b001c = (
        B001CForm.objects.filter(active=1, lead__company_name__iexact=company_name)
        .order_by("-updated_at", "-created_at")
        .first()
    )
    if b001c:
        standard = _format_standard(b001c.standard)
        if standard:
            return standard

    b001 = (
        B001Form.objects.filter(active=1, lead__company_name__iexact=company_name)
        .order_by("-updated_at", "-created_at")
        .first()
    )
    if b001:
        standard = _format_standard(b001.standard or getattr(b001.lead, "standard", []))
        if standard:
            return standard

    return _format_standard(getattr(plan, "ms_standards", ""))


def _attach_b001_standard(plans):
    for plan in plans:
        plan.b001_standard_display = _b001_standard_for_plan(plan)
    return plans


def _resolve_b030_scheme(standard):
    value = (standard or "").upper()
    food_markers = ("ISO 22000", "22000", "FSMS", "HACCP", "FSSC", "FSSAI", "FOOD")
    if any(marker in value for marker in food_markers):
        return "food"
    if any(marker in value for marker in ("ISO 13485", "13485", "MD-QMS", "MDQMS", "MDR")):
        return "mdqms"
    if any(marker in value for marker in ("ISO/IEC 27701", "ISO 27701", "27701", "PIMS")):
        return "pims"
    if any(marker in value for marker in ("ISO 27001", "27001", "ISMS", "PIMS", "BCMS", "ISO 22301", "22301", "IT-SMS", "ITSMS", "ISO 20000", "20000", "AIMS", "ISO 42001", "42001")):
        return "it"
    return "iso"


def _is_b030_food_scheme(source_standard="", report=None, post=None):
    values = [source_standard]
    if report is not None:
        values.extend(getattr(report, "management_standards", None) or [])
    if post is not None:
        values.extend(post.getlist("management_standards"))
    return _resolve_b030_scheme(_format_standard(values)) == "food"


def _show_b030_stage2_food_tables(source_standard="", report=None, post=None):
    values = [source_standard]
    if report is not None:
        values.extend(getattr(report, "management_standards", None) or [])
    if post is not None:
        values.extend(post.getlist("management_standards"))
    normalized = _format_standard(values).upper()
    return any(marker in normalized for marker in ("FSMS", "ISO 22000", "22000", "HACCP"))


def _b030_stage2_food_table_requirements(source_standard="", report=None, post=None):
    values = [source_standard]
    if report is not None:
        values.extend(getattr(report, "management_standards", None) or [])
    if post is not None:
        values.extend(post.getlist("management_standards"))
    normalized = _format_standard(values).upper()
    return {
        "fsms": any(marker in normalized for marker in ("FSMS", "ISO 22000", "22000")),
        "haccp": "HACCP" in normalized,
    }


def _qeo_stage2_management_standards(source_standard="", report=None):
    saved = getattr(report, "management_standards", None) if report else []
    normalized = _format_standard([source_standard]).upper()
    standards = []
    if any(marker in normalized for marker in ("ISO 9001", "9001", "QMS")):
        standards.append("QMS")
    if any(marker in normalized for marker in ("ISO 27001", "27001", "ISMS")):
        standards.append("ISMS")
    if any(marker in normalized for marker in ("ISO 20000", "20000", "IT-SMS", "ITSMS")):
        standards.append("IT-SMS")
    if any(marker in normalized for marker in ("ISO 22301", "22301", "BCMS")):
        standards.append("BCMS")
    if any(marker in normalized for marker in ("ISO 42001", "42001", "AIMS")):
        standards.append("AIMS")
    if any(marker in normalized for marker in ("ISO 14001", "14001", "EMS")):
        standards.append("EMS")
    if any(marker in normalized for marker in ("ISO 45001", "45001", "OHSMS", "OH&S", "OHS")):
        standards.append("OHSMS")
    if standards:
        for item in saved or []:
            label = str(item).strip()
            if label and label not in standards:
                standards.append(label)
        return standards

    if saved:
        return [str(item) for item in saved if str(item).strip()]

    return [
        item.strip()
        for item in str(source_standard or "").replace("/", ",").split(",")
        if item.strip()
    ]


def _clean_b030_team_value(value):
    if value is None:
        return ""
    if isinstance(value, (list, tuple, set)):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    text = str(value).strip()
    if text in ("[]", "[ ]", "None", "null"):
        return ""
    return text


def _looks_like_iaf_nace_codes(value):
    text = _clean_b030_team_value(value).upper()
    return "IAF" in text or "NACE" in text


def _b030_team_values(report=None, selected_plan=None):
    report_applicable_codes = _clean_b030_team_value(getattr(report, "applicable_iaf_nace_codes", "") if report else "")
    report_technical_expert = _clean_b030_team_value(getattr(report, "technical_experts", "") if report else "")
    plan_technical_expert = _clean_b030_team_value(getattr(selected_plan, "technical_expert", "") if selected_plan else "")

    applicable_codes = report_applicable_codes or plan_technical_expert
    technical_expert = report_technical_expert
    if not report_applicable_codes and _looks_like_iaf_nace_codes(report_technical_expert):
        applicable_codes = report_technical_expert
        technical_expert = ""

    return {
        "team_leader": _clean_b030_team_value(getattr(report, "team_leader", "") if report else "") or _clean_b030_team_value(getattr(selected_plan, "team_leader", "") if selected_plan else ""),
        "applicable_iaf_nace_codes": applicable_codes,
        "co_auditors": _clean_b030_team_value(getattr(report, "co_auditors", "") if report else "") or _clean_b030_team_value(getattr(selected_plan, "co_auditors", "") if selected_plan else ""),
        "technical_experts": technical_expert,
        "audit_observers": _clean_b030_team_value(getattr(report, "audit_observers", "") if report else "") or _clean_b030_team_value(getattr(selected_plan, "audit_observer", "") if selected_plan else ""),
    }


def _b030_client_name(report=None, selected_plan=None):
    return (
        _clean_b030_team_value(getattr(report, "company_name", "") if report else "")
        or _clean_b030_team_value(getattr(getattr(report, "b004_plan", None), "company_name", "") if report else "")
        or _clean_b030_team_value(getattr(selected_plan, "company_name", "") if selected_plan else "")
        or _clean_b030_team_value(getattr(report, "cpn", "") if report else "")
        or _clean_b030_team_value(getattr(getattr(report, "b004_plan", None), "cpn", "") if report else "")
        or _clean_b030_team_value(getattr(selected_plan, "cpn", "") if selected_plan else "")
        or _clean_b030_team_value(getattr(report, "arn", "") if report else "")
        or _clean_b030_team_value(getattr(getattr(report, "b004_plan", None), "arn", "") if report else "")
        or _clean_b030_team_value(getattr(selected_plan, "arn", "") if selected_plan else "")
        or "the organization"
    )


def _b030_template_for_scheme(scheme, stage="stage_1"):
    if scheme == "mdqms":
        if _normalize_b030_stage(stage) == "spa":
            return "pages/marketing/B030/b030_mdqms_spa_add.html"
        if _normalize_b030_stage(stage) == "stage_2":
            return "pages/marketing/B030/b030_mdqms_stage2_add.html"
        return "pages/marketing/B030/b030_mdqms_add.html"
    if _normalize_b030_stage(stage) == "stage_2":
        return "pages/marketing/B030/b030_stage2_add.html"

    template_map = {
        "food": [
            "pages/marketing/B030/b030_food_add.html",
            "pages/marketing/B030/b030_add.html",
        ],
        "it": [
            "pages/marketing/B030/b030_it_add.html",
            "pages/marketing/B030/b030_add.html",
        ],
        "pims": [
            "pages/marketing/B030/b030_pims_add.html",
            "pages/marketing/B030/b030_add.html",
        ],
    }
    return template_map.get(scheme, "pages/marketing/B030/b030_add.html")


def _normalize_b030_stage(value):
    return value if value in B030_STAGE_CHOICES else "stage_1"


def _b030_stage_label(value):
    return {
        "stage_1": "Stage 1",
        "stage_2": "Stage 2",
        "spa": "SPA",
    }.get(_normalize_b030_stage(value), "Stage 1")




def _b030_queryset_for_user(user):
    queryset = B030AuditReport.objects.filter(active=True)
    if is_b004_auditor_user(user) and not is_b004_internal_user(user):
        return queryset.filter(b004_plan__in=assigned_b004_queryset_for_user(user))
    return queryset

@login_required
def b030_report(request):
    reports = list(
        _b030_queryset_for_user(request.user)
        .select_related("b004_plan")
        .order_by("-created_at")
    )
    b030_save_message = request.session.pop("b030_save_message", None)
    
    # Backend mapping for Stage badges
    for report in reports:
        stages = []
        variant = report.report_variant
        if variant == "stage_1":
            stages.append({"name": "Stage 1", "css_class": "b030-badge-stage1"})
        elif variant == "stage_2":
            stages.append({"name": "Stage 2", "css_class": "b030-badge-stage2"})
        elif variant == "spa":
            stages.append({"name": "SPA", "css_class": "b030-badge-spa"})
        elif variant == "qeo":
            stages.append({"name": "QEO", "css_class": "b030-badge-stage2"})
        elif variant:
            stages.append({"name": variant.replace("_", " ").title(), "css_class": "b030-badge-default"})
        else:
            stages.append({"name": "Stage 1", "css_class": "b030-badge-stage1"})
                
        report.display_stages = stages
        saved_standards = _format_standard(report.management_standards or [])
        plan_standard = _format_standard([
            getattr(report.b004_plan, "ms_standards", "") if report.b004_plan else "",
        ])
        report.display_standard = saved_standards or plan_standard or "-"
    
    return render(request, 'pages/marketing/B030/b030_form.html', {
        'reports': reports,
        'b030_save_message': b030_save_message,
    })


@login_required
def b030_view(request, report_id):
    report = get_object_or_404(
        _b030_queryset_for_user(request.user).select_related("b004_plan").prefetch_related("auditees"),
        pk=report_id,
    )
    source_standard = ", ".join(report.management_standards or [])
    if not source_standard and report.b004_plan:
        source_standard = _b001_standard_for_plan(report.b004_plan)
    b030_scheme = _resolve_b030_scheme(source_standard)
    b030_is_food_scheme = _is_b030_food_scheme(source_standard, report=report)
    b030_show_stage2_food_tables = _show_b030_stage2_food_tables(source_standard, report=report)
    b030_stage2_food_requirements = _b030_stage2_food_table_requirements(source_standard, report=report)
    b030_stage2_qeo_like = b030_scheme in ("iso", "it") and not b030_show_stage2_food_tables
    sa_programme_functions = MDQMS_STAGE2_SA_PROGRAMME_FUNCTIONS if b030_scheme == "mdqms" else None
    recertification_defaults = [
        {"item": item, "notes": ""}
        for item in MDQMS_RECERTIFICATION_REQUIREMENTS
    ] if b030_scheme == "mdqms" else [
        {'item': 'If REA requires a Stage 1, then verify the Stage 1 findings', 'notes': ''},
    ]
    if report.report_variant in ("stage_2", "spa"):
        return render(request, "pages/marketing/B030/b030_stage2_pdf.html", {
            "report": report,
            "source_standard": source_standard,
            "b030_scheme": b030_scheme,
            "b030_is_food_scheme": b030_is_food_scheme,
            "b030_show_stage2_food_tables": b030_show_stage2_food_tables,
            "b030_stage2_qeo_like": b030_stage2_qeo_like,
            "b030_stage2_requires_fsms_table": b030_stage2_food_requirements["fsms"],
            "b030_stage2_requires_haccp_table": b030_stage2_food_requirements["haccp"],
            "previous_ncr_reviews": _stage2_rows_for_form(report, "previous_ncr_reviews", []),
            "it_stage2_readiness_points": _rows_with_saved_notes(IT_STAGE2_READINESS_POINTS, report.stage1_review_points),
            "logo_mark_verification": _stage2_fixed_logo_mark_rows(report) if b030_stage2_qeo_like else _stage2_rows_for_form(report, "logo_mark_verification", []),
            "ncr_details": _stage2_rows_for_form(report, "ncr_details", []),
            "surveillance_programme": _stage2_sa_programme_for_form(
                report,
                functions=sa_programme_functions,
                qeo=b030_stage2_qeo_like,
            ),
            "recertification_review": _stage2_qeo_recertification_rows(report) if b030_stage2_qeo_like else _stage2_rows_for_form(report, "recertification_review", recertification_defaults),
            "integration_points": _integration_rows_for_form(report),
            "location_rows": _location_rows_for_form(report),
            "stage2_objectives": _stage2_objectives_for_form(report),
            "b030_team_values": _b030_team_values(report, report.b004_plan),
            "b030_client_name": _b030_client_name(report, report.b004_plan),
            "food_specific_audit_rows": _food_specific_rows_for_form(report),
            "food_common_clauses": _rows_with_evidence_for_display(report.food_common_clause_audit),
            "food_iso_22000_clauses": _rows_with_evidence_for_display(report.food_iso_22000_clause_audit),
            "food_haccp_codex_clauses": _rows_with_evidence_for_display(report.food_haccp_codex_clause_audit),
            "common_audit_trail": _rows_with_evidence_for_display(report.audit_trail_common),
            "qms_audit_trail": _rows_with_evidence_for_display(report.audit_trail_qms),
            "ems_audit_trail": _rows_with_evidence_for_display(report.audit_trail_ems),
            "ohsms_audit_trail": _rows_with_evidence_for_display(report.audit_trail_ohsms),
            "isms_audit_trail": _rows_with_evidence_for_display(report.audit_trail_isms),
            "aims_audit_trail": _rows_with_evidence_for_display(report.audit_trail_aims),
            "qeo_md22_clause_rows": _qeo_md22_rows_for_form(report),
            "page_title": f"{_b030_stage_label(report.report_variant)} Audit Report - {report.company_name or report.arn or report.pk}",
        })
    return render(request, "pages/marketing/B030/b030_pdf.html", {
        "report": report,
        "source_standard": source_standard,
        "b030_scheme": b030_scheme,
        "b030_is_food_scheme": b030_is_food_scheme,
        "location_rows": _location_rows_for_form(report),
        "stage1_review_points": _rows_with_saved_notes(IT_STAGE2_READINESS_POINTS if b030_scheme == "it" else STAGE1_REVIEW_POINTS, report.stage1_review_points),
        "it_stage2_readiness_points": _rows_with_saved_notes(IT_STAGE2_READINESS_POINTS, report.stage1_review_points),
        "it_isms_sampling_points": _rows_with_saved_notes(IT_ISMS_SAMPLING_POINTS, report.isms_sampling_points),
        "it_sms_sampling_points": _rows_with_saved_notes(IT_SMS_SAMPLING_POINTS, report.itsms_sampling_points),
        "integration_points": _integration_rows_for_form(report),
        "common_audit_trail": _rows_with_saved_notes(IT_COMMON_AUDIT_TRAIL if b030_scheme == "it" else COMMON_AUDIT_TRAIL, report.audit_trail_common),
        "food_specific_audit_rows": _food_specific_rows_for_form(report),
        "food_common_clauses": _rows_with_evidence_for_display(report.food_common_clause_audit),
        "food_iso_22000_clauses": _rows_with_evidence_for_display(report.food_iso_22000_clause_audit),
        "food_haccp_codex_clauses": _rows_with_evidence_for_display(report.food_haccp_codex_clause_audit),
        "food_stage2_readiness_rows": _readiness_rows_for_form(report),
        "criteria_points": _split_stage1_criteria_text(report.audit_criteria),
        "objective_display": _split_stage1_objective_text(report.audit_objective),
        "b030_team_values": _b030_team_values(report, report.b004_plan),
        "b030_client_name": _b030_client_name(report, report.b004_plan),
        "page_title": f"B030 Audit Report - {report.company_name or report.arn or report.pk}",
    })


@login_required
def b030_add(request, report_id=None):
    report = None
    if report_id:
        report = get_object_or_404(
            _b030_queryset_for_user(request.user).select_related("b004_plan").prefetch_related("auditees"),
            pk=report_id,
        )

    plans_queryset = B004AuditPlan.objects.filter(
            active=True,
            acknowledgements__acknowledged=True
        )
    if is_b004_auditor_user(request.user) and not is_b004_internal_user(request.user):
        plans_queryset = plans_queryset.filter(pk__in=assigned_b004_queryset_for_user(request.user).values("pk"))

    plans = list(plans_queryset.distinct().order_by("-created_at"))
    _attach_b001_standard(plans)
    
    plan_id = request.GET.get('plan_id')
    selected_plan = report.b004_plan if report else None
    if plan_id and not selected_plan:
        selected_plan = next((plan for plan in plans if str(plan.id) == str(plan_id)), None)
    if selected_plan and not hasattr(selected_plan, "b001_standard_display"):
        selected_plan.b001_standard_display = _b001_standard_for_plan(selected_plan)
    selected_stage = _normalize_b030_stage(
        request.GET.get("stage") or getattr(report, "report_variant", None)
    )
    source_standard_values = []
    if selected_plan:
        source_standard_values.extend([
            getattr(selected_plan, "b001_standard_display", ""),
            getattr(selected_plan, "ms_standards", ""),
        ])
    source_standard = _format_standard(source_standard_values)
    if report and not source_standard:
        source_standard = ", ".join(report.management_standards or [])
    b030_scheme = _resolve_b030_scheme(source_standard)
    b030_is_food_scheme = _is_b030_food_scheme(source_standard, report=report)
    b030_show_stage2_food_tables = _show_b030_stage2_food_tables(source_standard, report=report)
    b030_stage2_food_requirements = _b030_stage2_food_table_requirements(source_standard, report=report)
    b030_stage2_qeo_like = b030_scheme in ("iso", "it") and not b030_show_stage2_food_tables
    sa_programme_functions = MDQMS_STAGE2_SA_PROGRAMME_FUNCTIONS if b030_scheme == "mdqms" else None
    recertification_defaults = [
        {"item": item, "notes": ""}
        for item in MDQMS_RECERTIFICATION_REQUIREMENTS
    ] if b030_scheme == "mdqms" else [
        {'item': 'If REA requires a Stage 1, then verify the Stage 1 findings', 'notes': ''},
    ]
    
    if request.method == "POST":
        selected_plan = next((plan for plan in plans if str(plan.id) == str(request.POST.get('b004_plan_id'))), None)
        if not selected_plan:
            messages.error(request, "Please select a valid acknowledged B004 client.")
            return redirect('b030_add')

        # Normalize requirement strings from POST data to ensure consistent matching
        # when reloading the form (browsers may alter line endings in hidden inputs).
        def _norm_req_list(key):
            return [
                _normalize_requirement_key(v)
                for v in request.POST.getlist(key)
            ]

        stage1_review_points = [
            {"requirement": point, "auditor_notes": notes, "result": ""}
            for point, notes in zip(
                _norm_req_list('stage1_requirement[]'),
                request.POST.getlist('stage1_notes[]'),
            )
            if point or notes
        ]
        isms_sampling_points = [
            {"requirement": point, "auditor_notes": notes, "result": ""}
            for point, notes in zip(
                _norm_req_list('isms_sampling_requirement[]'),
                request.POST.getlist('isms_sampling_notes[]'),
            )
            if point or notes
        ]
        itsms_sampling_points = [
            {"requirement": point, "auditor_notes": notes, "result": ""}
            for point, notes in zip(
                _norm_req_list('itsms_sampling_requirement[]'),
                request.POST.getlist('itsms_sampling_notes[]'),
            )
            if point or notes
        ]
        integration_confirmation = [
            {"point": point, "rating": rating}
            for point, rating in zip(
                request.POST.getlist('integration_point[]'),
                request.POST.getlist('integration_rating[]'),
            )
            if point or rating
        ]
        audit_trail_common = _qeo_clause_rows(request.POST, "common")
        audit_trail_qms = _qeo_clause_rows(request.POST, "qms")
        audit_trail_ems = _qeo_clause_rows(request.POST, "ems")
        audit_trail_ohsms = _qeo_clause_rows(request.POST, "ohsms")
        audit_trail_isms = _qeo_clause_rows(request.POST, "isms")
        audit_trail_aims = _qeo_clause_rows(request.POST, "aims")
        previous_ncr_reviews = _rows_from_stage2_lists(request.POST, [
            ('previous_ncr_reference[]', 'reference'),
            ('previous_ncr_closure[]', 'closure'),
            ('previous_ncr_status[]', 'status'),
            ('previous_ncr_notes[]', 'notes'),
        ])
        logo_mark_verification = _rows_from_stage2_lists(request.POST, [
            ('logo_mark_item[]', 'item'),
            ('logo_mark_status[]', 'status'),
            ('logo_mark_notes[]', 'notes'),
        ])
        ncr_details = _rows_from_stage2_lists(request.POST, [
            ('ncr_clause[]', 'clause'),
            ('ncr_category[]', 'category'),
            ('ncr_description[]', 'description'),
            ('ncr_action[]', 'action'),
            ('ncr_reference[]', 'reference'),
            ('ncr_requirement[]', 'requirement'),
            ('ncr_evidence[]', 'evidence'),
            ('ncr_responsible[]', 'responsible'),
        ])
        surveillance_programme = _stage2_sa_programme_from_post(request.POST)
        recertification_review = _rows_from_stage2_lists(request.POST, [
            ('recertification_item[]', 'item'),
            ('recertification_notes[]', 'notes'),
        ])
        qeo_md22_clause_rows = _rows_from_stage2_lists(request.POST, [
            ('qeo_md22_requirement[]', 'requirement'),
            ('qeo_md22_notes[]', 'notes'),
        ])

        with transaction.atomic():
            if report is None:
                report = B030AuditReport(created_by=request.user)

            report.b004_plan = selected_plan
            report.report_variant = _normalize_b030_stage(request.POST.get("report_stage"))
            report.company_name = request.POST.get('companyName') or selected_plan.company_name or selected_plan.cpn or selected_plan.arn
            report.address = request.POST.get('address') or selected_plan.address
            report.temporary_site = request.POST.get('temporary_site') or selected_plan.temporary_sites_to_visit
            report.scope = request.POST.get('scope') or selected_plan.audit_scope
            report.cpn = request.POST.get('cpn') or selected_plan.cpn
            report.arn = request.POST.get('final_arn') or request.POST.get('arn') or selected_plan.arn
            report.no_of_employees = request.POST.get('no_of_employees') or None
            report.no_of_shifts = request.POST.get('no_of_shifts') or selected_plan.operating_shifts
            report.accreditations = request.POST.get('accreditations')
            report.key_contact_person = request.POST.get('key_contact_person') or selected_plan.client_representative
            report.audit_start_date = parse_date(request.POST.get('audit_start_date') or "")
            report.audit_completion_date = parse_date(request.POST.get('audit_completion_date') or "")
            report.company_key_documented_information_reference = request.POST.get('company_key_documented_information_reference')
            report.audit_cycle = request.POST.getlist('audit_cycle')
            report.management_standards = request.POST.getlist('management_standards')
            report.audit_type = request.POST.getlist('audit_type')
            report.aims_organization_type = request.POST.getlist('aims_organization_type')
            report.soa_isms_aims = request.POST.get('soa_isms_aims')
            post_scheme = _resolve_b030_scheme(_format_standard([
                request.POST.get('source_standard'),
                getattr(selected_plan, "b001_standard_display", ""),
                getattr(selected_plan, "ms_standards", ""),
            ]))
            report.team_leader = _clean_b030_team_value(request.POST.get('team_leader')) or selected_plan.team_leader
            report.co_auditors = _clean_b030_team_value(request.POST.get('co_auditors')) or _clean_b030_team_value(selected_plan.co_auditors)
            if post_scheme in ("iso", "it"):
                report.applicable_iaf_nace_codes = _clean_b030_team_value(request.POST.get('applicable_iaf_nace_codes')) or _clean_b030_team_value(selected_plan.technical_expert)
                report.technical_experts = _clean_b030_team_value(request.POST.get('technical_experts'))
            else:
                report.applicable_iaf_nace_codes = _clean_b030_team_value(request.POST.get('applicable_iaf_nace_codes'))
                report.technical_experts = _clean_b030_team_value(request.POST.get('technical_experts')) or _clean_b030_team_value(selected_plan.technical_expert)
            report.audit_observers = _clean_b030_team_value(request.POST.get('audit_observers')) or _clean_b030_team_value(selected_plan.audit_observer)
            report.audit_man_days = _decimal_or_none(request.POST.get('audit_man_days'))
            report.audit_criteria = request.POST.get('audit_criteria')
            if report.report_variant == "stage_2" and request.POST.getlist("stage2_objectives"):
                report.audit_objective = json.dumps(_stage2_objectives_from_post(request.POST))
            else:
                report.audit_objective = request.POST.get('audit_objective')
            report.changes_to_audit_objectives_scope_criteria = request.POST.get('changes_to_audit_objectives_scope_criteria')
            report.suspension_verification = request.POST.get('suspension_verification')
            report.audit_plan_deviation_reason = request.POST.get('audit_plan_deviation_reason')
            report.audit_time_deviation_termination_reason = request.POST.get('audit_time_deviation_termination_reason')
            report.audit_programme_significant_issues = request.POST.get('audit_programme_significant_issues')
            report.areas_assessed = request.POST.get('areas_assessed')
            report.activity_flow_chart_isms = request.POST.get('activity_flow_chart_isms')
            report.audit_conclusion_summary = request.POST.get('audit_conclusion_summary')
            report.site_visit_summary = request.POST.get('site_visit_summary')
            report.non_applicability_justification = request.POST.get('non_applicability_justification')
            report.positive_points = request.POST.get('positive_points')
            report.areas_of_concern = request.POST.get('areas_of_concern')
            report.opportunities_for_improvement = request.POST.get('opportunities_for_improvement')
            report.observations = request.POST.get('observations')
            report.audit_criteria_objective_confirmation = request.POST.get('audit_criteria_objective_confirmation')
            report.serious_incident_details = request.POST.get('serious_incident_details')
            report.other_shift_audit_records = request.POST.get('other_shift_audit_records')
            report.temporary_site_objective_evidence = request.POST.get('temporary_site_objective_evidence')
            report.non_conflict_confirmation = request.POST.get('non_conflict_confirmation') == 'on'
            report.audit_report_acceptance_confirmation = request.POST.get('audit_report_acceptance_confirmation') == 'on'
            report.recommendation_decision = request.POST.get('recommendation_decision')
            report.recommendation_notes = request.POST.get('recommendation_notes')
            spa_reason_types = [value for value in request.POST.getlist('spa_reason_type[]') if value]
            spa_reason_detail = (request.POST.get('spa_reason') or "").strip()
            if spa_reason_types and spa_reason_detail:
                report.spa_reason = f"{', '.join(spa_reason_types)}\n{spa_reason_detail}"
            elif spa_reason_types:
                report.spa_reason = ", ".join(spa_reason_types)
            else:
                report.spa_reason = spa_reason_detail
            report.spa_recommended_mandays = _decimal_or_none(request.POST.get('spa_recommended_mandays'))
            report.spa_conduct_by_date = parse_date(request.POST.get('spa_conduct_by_date') or "")
            report.spa_client_readiness_notes = request.POST.get('spa_client_readiness_notes')
            report.location_activities = _rows_from_lists(request.POST, ['location_name[]', 'location_activity[]'])
            report.integration_confirmation = integration_confirmation
            report.previous_ncr_reviews = previous_ncr_reviews
            report.logo_mark_verification = logo_mark_verification
            report.ncr_details = ncr_details
            report.surveillance_programme = surveillance_programme
            report.recertification_review = recertification_review
            report.stage1_review_points = stage1_review_points
            report.isms_sampling_points = isms_sampling_points
            report.itsms_sampling_points = itsms_sampling_points
            report.audit_trail_common = audit_trail_common
            report.audit_trail_qms = audit_trail_qms
            report.audit_trail_ems = audit_trail_ems
            report.audit_trail_ohsms = audit_trail_ohsms
            report.audit_trail_isms = audit_trail_isms
            report.audit_trail_aims = audit_trail_aims
            report.interested_party_interviews = qeo_md22_clause_rows
            report.food_specific_audit = _food_specific_rows_from_post(request.POST)
            report.food_common_clause_audit = _food_clause_rows(request.POST, "food_common")
            report.food_iso_22000_clause_audit = _food_clause_rows(request.POST, "food_iso22000")
            report.food_haccp_codex_clause_audit = _food_clause_rows(request.POST, "food_haccp_codex")
            report.food_stage2_readiness = _food_readiness_rows(request.POST)
            report.report_finalized_by = request.POST.get('report_finalized_by')
            report.report_finalized_date = parse_date(request.POST.get('report_finalized_date') or "")
            report.save()

            report.auditees.all().delete()
            report.audit_findings.all().delete()

            for index, name in enumerate(request.POST.getlist('auditee_name[]'), start=1):
                if not name.strip():
                    continue
                opening_meeting = ((request.POST.getlist('auditee_open[]') + [""] * index)[index - 1] or "").strip()[:10]
                closing_meeting = ((request.POST.getlist('auditee_close[]') + [""] * index)[index - 1] or "").strip()[:10]
                B030Auditee.objects.create(
                    report=report,
                    sr_no=index,
                    name=name.strip(),
                    department=(request.POST.getlist('auditee_dept[]') + [""] * index)[index - 1],
                    designation=(request.POST.getlist('auditee_desig[]') + [""] * index)[index - 1],
                    opening_meeting=opening_meeting,
                    closing_meeting=closing_meeting,
                )

            for section, rows in (("stage1", stage1_review_points), ("isms_sampling", isms_sampling_points), ("itsms_sampling", itsms_sampling_points), ("common", audit_trail_common), ("qms", audit_trail_qms), ("ems", audit_trail_ems), ("ohsms", audit_trail_ohsms), ("isms", audit_trail_isms), ("aims", audit_trail_aims)):
                for index, row in enumerate(rows, start=1):
                    if not (row.get('auditor_notes') or row.get('result')):
                        continue
                    B030AuditFinding.objects.create(
                        report=report,
                        section=section,
                        sr_no=index,
                        requirement=row.get('requirement') or "",
                        auditor_notes=row.get('auditor_notes') or "",
                        result=row.get('result') or "",
                    )

        request.session["b030_save_message"] = "B030 form is saved."
        return redirect('b030_report')
        
    return render(request, _b030_template_for_scheme(b030_scheme, selected_stage), {
        'plans': plans,
        'selected_plan': selected_plan,
        'report': report,
        'is_edit': bool(report),
        'selected_stage': selected_stage,
        'selected_stage_label': _b030_stage_label(selected_stage),
        'location_rows': _location_rows_for_form(report),
        'source_standard': source_standard,
        'b030_scheme': b030_scheme,
        'b030_is_food_scheme': b030_is_food_scheme,
        'b030_show_stage2_food_tables': b030_show_stage2_food_tables,
        'b030_stage2_qeo_like': b030_stage2_qeo_like,
        'b030_stage2_requires_fsms_table': b030_stage2_food_requirements["fsms"],
        'b030_stage2_requires_haccp_table': b030_stage2_food_requirements["haccp"],
        'qeo_stage2_management_standards': _qeo_stage2_management_standards(source_standard, report=report),
        'stage1_review_points': _rows_with_saved_notes(IT_STAGE2_READINESS_POINTS if b030_scheme == "it" else STAGE1_REVIEW_POINTS, report.stage1_review_points if report else []),
        'it_stage2_readiness_points': _rows_with_saved_notes(IT_STAGE2_READINESS_POINTS, report.stage1_review_points if report else []),
        'it_isms_sampling_points': _rows_with_saved_notes(IT_ISMS_SAMPLING_POINTS, report.isms_sampling_points if report else []),
        'it_sms_sampling_points': _rows_with_saved_notes(IT_SMS_SAMPLING_POINTS, report.itsms_sampling_points if report else []),
        'integration_points': _integration_rows_for_form(report),
        'pims_audit_trail': _rows_with_saved_notes(PIMS_AUDIT_TRAIL, report.audit_trail_qms if report else []),
        'common_audit_trail': _rows_with_saved_notes(IT_COMMON_AUDIT_TRAIL if b030_scheme == "it" else COMMON_AUDIT_TRAIL, report.audit_trail_common if report else []),
        'qms_audit_trail': _rows_with_saved_notes(IT_QMS_CLAUSES if b030_scheme == "it" else QMS_CLAUSES, report.audit_trail_qms if report else []),
        'mdqms_qms_audit_trail': _mdqms_qms_rows_for_form(report),
        'ems_audit_trail': _rows_with_saved_notes(IT_SMS_CLAUSES if b030_scheme == "it" else EMS_CLAUSES, report.audit_trail_ems if report else []),
        'ohsms_audit_trail': _rows_with_saved_notes(IT_BCMS_CLAUSES if b030_scheme == "it" else OHSMS_CLAUSES, report.audit_trail_ohsms if report else []),
        'isms_audit_trail': _rows_with_saved_notes(IT_ISMS_CLAUSES, report.audit_trail_isms if report else []),
        'aims_audit_trail': _rows_with_saved_notes(IT_AIMS_CLAUSES, report.audit_trail_aims if report else []),
        'qeo_md22_clause_rows': _qeo_md22_rows_for_form(report),
        'food_specific_audit_rows': _food_specific_rows_for_form(report),
        'food_common_clauses': _food_common_rows_for_form(report),
        'food_iso_22000_clauses': _rows_with_saved_notes(FOOD_ISO_22000_CLAUSES, report.food_iso_22000_clause_audit if report else []),
        'food_haccp_codex_clauses': _rows_with_saved_notes(FOOD_HACCP_CODEX_CLAUSES, report.food_haccp_codex_clause_audit if report else []),
        'food_stage2_readiness_rows': _readiness_rows_for_form(report),
        'previous_ncr_reviews': _stage2_rows_for_form(report, "previous_ncr_reviews", [
            {'reference': '', 'status': '', 'notes': '', 'closure': ''},
        ]),
        'logo_mark_verification': _stage2_fixed_logo_mark_rows(report) if b030_stage2_qeo_like else _stage2_rows_for_form(report, "logo_mark_verification", [
            {'item': 'Use of BSCIC Logo as per form B026', 'status': '', 'notes': ''},
            {'item': 'Use of NABCB Mark as per form B055', 'status': '', 'notes': ''},
            {'item': 'Use of JAS-ANZ Mark as per form B056', 'status': '', 'notes': ''},
            {'item': 'Please verify the website / newsletter if applicable for information related certification', 'status': '', 'notes': ''},
            {'item': 'Any other relevant information (e.g., public information, comments on the audit report from the client)', 'status': '', 'notes': ''},
            {'item': 'Any significant change that affects the management system of the client since the last audit took place', 'status': '', 'notes': ''},
            {'item': 'Any other matter assessed', 'status': '', 'notes': ''},
            {'item': 'Any other matter unresolved', 'status': '', 'notes': ''},
        ]),
        'ncr_details': _stage2_rows_for_form(report, "ncr_details", [
            {'reference': '', 'category': '', 'requirement': '', 'description': '', 'evidence': '', 'responsible': ''},
        ]),
        'surveillance_programme': _stage2_sa_programme_for_form(
            report,
            functions=sa_programme_functions,
            qeo=b030_stage2_qeo_like,
        ),
        'recertification_review': _stage2_qeo_recertification_rows(report) if b030_stage2_qeo_like else _stage2_rows_for_form(report, "recertification_review", recertification_defaults),
        'stage2_objectives': _stage2_objectives_for_form(report),
        'b030_team_values': _b030_team_values(report, selected_plan),
        'b030_client_name': _b030_client_name(report, selected_plan),
    })
