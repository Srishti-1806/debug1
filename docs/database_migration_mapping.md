# Database Migration Mapping

Generated from the live Django app registry for the home app. Model count: 68. Auto-created through tables: 2.

## CustomUser
Table: home_customuser

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| password | password | CharField | false |  |  | false |
| last_login | last_login | DateTimeField | true |  |  | false |
| is_superuser | is_superuser | BooleanField | false |  |  | false |
| username | username | CharField | false |  |  | true |
| first_name | first_name | CharField | false |  |  | false |
| last_name | last_name | CharField | false |  |  | false |
| email | email | CharField | false |  |  | false |
| is_staff | is_staff | BooleanField | false |  |  | false |
| is_active | is_active | BooleanField | false |  |  | false |
| date_joined | date_joined | DateTimeField | false |  |  | false |
| user_type | user_type | TextField | false |  |  | false |
| user_type_detail | user_type_detail | TextField | true |  |  | false |
| TL | TL | CharField | true |  |  | false |
| type | type | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| batch_create | batch_create | CharField | true |  |  | false |
| workField | workField | CharField | true |  |  | false |
| securityKey | securityKey | CharField | true |  |  | false |
| signature | signature | CharField | true |  |  | false |
| department | department | JSONField | false |  |  | false |

### Relationships
- groups: ManyToManyField -> auth.Group (through home_customuser_groups)
- user_permissions: ManyToManyField -> auth.Permission (through home_customuser_user_permissions)

### Foreign Keys
- None

### Unique Constraints
- field_unique: ['username']

### JSON Mapping
```json
{
  "table_name": "home_customuser",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "password": {
      "type": "CharField",
      "nullable": false
    },
    "last_login": {
      "type": "DateTimeField",
      "nullable": true
    },
    "is_superuser": {
      "type": "BooleanField",
      "nullable": false
    },
    "username": {
      "type": "CharField",
      "nullable": false
    },
    "first_name": {
      "type": "CharField",
      "nullable": false
    },
    "last_name": {
      "type": "CharField",
      "nullable": false
    },
    "email": {
      "type": "CharField",
      "nullable": false
    },
    "is_staff": {
      "type": "BooleanField",
      "nullable": false
    },
    "is_active": {
      "type": "BooleanField",
      "nullable": false
    },
    "date_joined": {
      "type": "DateTimeField",
      "nullable": false
    },
    "user_type": {
      "type": "TextField",
      "nullable": false
    },
    "user_type_detail": {
      "type": "TextField",
      "nullable": true
    },
    "TL": {
      "type": "CharField",
      "nullable": true
    },
    "type": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "batch_create": {
      "type": "CharField",
      "nullable": true
    },
    "workField": {
      "type": "CharField",
      "nullable": true
    },
    "securityKey": {
      "type": "CharField",
      "nullable": true
    },
    "signature": {
      "type": "CharField",
      "nullable": true
    },
    "department": {
      "type": "JSONField",
      "nullable": false
    }
  }
}
```

## Batches
Table: home_batches

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| batchNo | batchNo | CharField | true |  |  | false |
| lead | lead | CharField | true |  |  | false |
| observer | observer | CharField | true |  |  | false |
| supporter | supporter | CharField | true |  |  | false |
| witness | witness | CharField | true |  |  | false |
| batchType | batchType | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| student | student | CharField | true |  |  | false |
| startDate | startDate | DateField | true |  |  | false |
| endDate | endDate | DateField | true |  |  | false |
| start_timing | start_timing | TimeField | true |  |  | false |
| end_timing | end_timing | TimeField | true |  |  | false |
| language | language | CharField | true |  |  | false |
| monitor | monitor | CharField | true |  |  | false |
| type | type | CharField | true |  |  | false |
| subType | subType | CharField | true |  |  | false |
| classType | classType | CharField | true |  |  | false |
| batchSide | batchSide | CharField | true |  |  | false |
| link | link | CharField | true |  |  | false |
| host_id | host_id | CharField | true |  |  | false |
| host_password | host_password | CharField | true |  |  | false |
| duration | duration | TextField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_batches",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "batchNo": {
      "type": "CharField",
      "nullable": true
    },
    "lead": {
      "type": "CharField",
      "nullable": true
    },
    "observer": {
      "type": "CharField",
      "nullable": true
    },
    "supporter": {
      "type": "CharField",
      "nullable": true
    },
    "witness": {
      "type": "CharField",
      "nullable": true
    },
    "batchType": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "student": {
      "type": "CharField",
      "nullable": true
    },
    "startDate": {
      "type": "DateField",
      "nullable": true
    },
    "endDate": {
      "type": "DateField",
      "nullable": true
    },
    "start_timing": {
      "type": "TimeField",
      "nullable": true
    },
    "end_timing": {
      "type": "TimeField",
      "nullable": true
    },
    "language": {
      "type": "CharField",
      "nullable": true
    },
    "monitor": {
      "type": "CharField",
      "nullable": true
    },
    "type": {
      "type": "CharField",
      "nullable": true
    },
    "subType": {
      "type": "CharField",
      "nullable": true
    },
    "classType": {
      "type": "CharField",
      "nullable": true
    },
    "batchSide": {
      "type": "CharField",
      "nullable": true
    },
    "link": {
      "type": "CharField",
      "nullable": true
    },
    "host_id": {
      "type": "CharField",
      "nullable": true
    },
    "host_password": {
      "type": "CharField",
      "nullable": true
    },
    "duration": {
      "type": "TextField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## BatchDoc
Table: home_batchdoc

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| batch | batch_id | ForeignKey | false | ForeignKey | home.Batches | false |
| taf | taf | JSONField | false |  |  | false |
| iif | iif | JSONField | false |  |  | false |
| ckir | ckir | JSONField | false |  |  | false |
| ptdsc | ptdsc | JSONField | false |  |  | false |
| trainingHour | trainingHour | JSONField | false |  |  | false |
| whatsappChat | whatsappChat | JSONField | false |  |  | false |
| chpha | chpha | JSONField | false |  |  | false |
| concession | concession | JSONField | false |  |  | false |
| tsf | tsf | JSONField | false |  |  | false |
| loaded | loaded | JSONField | false |  |  | false |
| attendence | attendence | JSONField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- batch: ForeignKey -> home.Batches

### Foreign Keys
- batch -> home.Batches on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_batchdoc",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "batch": {
      "type": "ForeignKey",
      "nullable": false
    },
    "taf": {
      "type": "JSONField",
      "nullable": false
    },
    "iif": {
      "type": "JSONField",
      "nullable": false
    },
    "ckir": {
      "type": "JSONField",
      "nullable": false
    },
    "ptdsc": {
      "type": "JSONField",
      "nullable": false
    },
    "trainingHour": {
      "type": "JSONField",
      "nullable": false
    },
    "whatsappChat": {
      "type": "JSONField",
      "nullable": false
    },
    "chpha": {
      "type": "JSONField",
      "nullable": false
    },
    "concession": {
      "type": "JSONField",
      "nullable": false
    },
    "tsf": {
      "type": "JSONField",
      "nullable": false
    },
    "loaded": {
      "type": "JSONField",
      "nullable": false
    },
    "attendence": {
      "type": "JSONField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## BatchMCC
Table: home_batchmcc

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| batchNo | batchNo_id | ForeignKey | false | ForeignKey | home.Batches | false |
| preparedBy | preparedBy | CharField | true |  |  | false |
| completionDate | completionDate | DateField | true |  |  | false |
| one | one | CharField | true |  |  | false |
| two | two | CharField | true |  |  | false |
| three | three | CharField | true |  |  | false |
| four | four | CharField | true |  |  | false |
| five | five | CharField | true |  |  | false |
| six | six | CharField | true |  |  | false |
| seven | seven | CharField | true |  |  | false |
| eight | eight | CharField | true |  |  | false |
| nine | nine | CharField | true |  |  | false |
| ten | ten | CharField | true |  |  | false |
| eleven | eleven | CharField | true |  |  | false |
| twelve | twelve | CharField | true |  |  | false |
| thirteen | thirteen | CharField | true |  |  | false |
| forteen | forteen | CharField | true |  |  | false |
| fifteen | fifteen | CharField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- batchNo: ForeignKey -> home.Batches

### Foreign Keys
- batchNo -> home.Batches on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_batchmcc",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "batchNo": {
      "type": "ForeignKey",
      "nullable": false
    },
    "preparedBy": {
      "type": "CharField",
      "nullable": true
    },
    "completionDate": {
      "type": "DateField",
      "nullable": true
    },
    "one": {
      "type": "CharField",
      "nullable": true
    },
    "two": {
      "type": "CharField",
      "nullable": true
    },
    "three": {
      "type": "CharField",
      "nullable": true
    },
    "four": {
      "type": "CharField",
      "nullable": true
    },
    "five": {
      "type": "CharField",
      "nullable": true
    },
    "six": {
      "type": "CharField",
      "nullable": true
    },
    "seven": {
      "type": "CharField",
      "nullable": true
    },
    "eight": {
      "type": "CharField",
      "nullable": true
    },
    "nine": {
      "type": "CharField",
      "nullable": true
    },
    "ten": {
      "type": "CharField",
      "nullable": true
    },
    "eleven": {
      "type": "CharField",
      "nullable": true
    },
    "twelve": {
      "type": "CharField",
      "nullable": true
    },
    "thirteen": {
      "type": "CharField",
      "nullable": true
    },
    "forteen": {
      "type": "CharField",
      "nullable": true
    },
    "fifteen": {
      "type": "CharField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Leads
Table: home_leads

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| first_name | first_name | CharField | true |  |  | false |
| middle_name | middle_name | CharField | true |  |  | false |
| last_name | last_name | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| email | email | CharField | true |  |  | false |
| country | country | CharField | true |  |  | false |
| company_name | company_name | TextField | true |  |  | false |
| designation | designation | CharField | true |  |  | false |
| enquiry | enquiry | CharField | true |  |  | false |
| tenderPortal | tenderPortal | CharField | true |  |  | false |
| tenderID | tenderID | CharField | true |  |  | false |
| standard | standard | JSONField | false |  |  | false |
| accreditation_comment | accreditation_comment | CharField | true |  |  | false |
| certInQuestionnare | certInQuestionnare | CharField | true |  |  | false |
| reference | reference | CharField | true |  |  | false |
| comment | comment | CharField | true |  |  | false |
| status | status | CharField | true |  |  | false |
| ip | ip | CharField | true |  |  | false |
| traintype | traintype | CharField | true |  |  | false |
| trainSubtype | trainSubtype | CharField | true |  |  | false |
| enteredBy | enteredBy | CharField | true |  |  | false |
| assignedTo | assignedTo | CharField | true |  |  | false |
| assignedToleader | assignedToleader | CharField | true |  |  | false |
| reassign | reassign | CharField | true |  |  | false |
| review | review | CharField | true |  |  | false |
| market_form | market_form | CharField | true |  |  | false |
| directType | directType | CharField | true |  |  | false |
| auditMode | auditMode | CharField | true |  |  | false |
| auditReason | auditReason | CharField | true |  |  | false |
| currency | currency | CharField | true |  |  | false |
| totalAmount | totalAmount | CharField | true |  |  | false |
| paidAmount | paidAmount | CharField | true |  |  | false |
| unpaidAmount | unpaidAmount | CharField | true |  |  | false |
| payment_record | payment_record | TextField | true |  |  | false |
| state | state | CharField | true |  |  | false |
| district | district | CharField | true |  |  | false |
| pincode | pincode | CharField | true |  |  | false |
| payment | payment | TextField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| lostReason | lostReason | TextField | true |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| lastModify | lastModify | JSONField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_leads",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "first_name": {
      "type": "CharField",
      "nullable": true
    },
    "middle_name": {
      "type": "CharField",
      "nullable": true
    },
    "last_name": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "email": {
      "type": "CharField",
      "nullable": true
    },
    "country": {
      "type": "CharField",
      "nullable": true
    },
    "company_name": {
      "type": "TextField",
      "nullable": true
    },
    "designation": {
      "type": "CharField",
      "nullable": true
    },
    "enquiry": {
      "type": "CharField",
      "nullable": true
    },
    "tenderPortal": {
      "type": "CharField",
      "nullable": true
    },
    "tenderID": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "JSONField",
      "nullable": false
    },
    "accreditation_comment": {
      "type": "CharField",
      "nullable": true
    },
    "certInQuestionnare": {
      "type": "CharField",
      "nullable": true
    },
    "reference": {
      "type": "CharField",
      "nullable": true
    },
    "comment": {
      "type": "CharField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": true
    },
    "ip": {
      "type": "CharField",
      "nullable": true
    },
    "traintype": {
      "type": "CharField",
      "nullable": true
    },
    "trainSubtype": {
      "type": "CharField",
      "nullable": true
    },
    "enteredBy": {
      "type": "CharField",
      "nullable": true
    },
    "assignedTo": {
      "type": "CharField",
      "nullable": true
    },
    "assignedToleader": {
      "type": "CharField",
      "nullable": true
    },
    "reassign": {
      "type": "CharField",
      "nullable": true
    },
    "review": {
      "type": "CharField",
      "nullable": true
    },
    "market_form": {
      "type": "CharField",
      "nullable": true
    },
    "directType": {
      "type": "CharField",
      "nullable": true
    },
    "auditMode": {
      "type": "CharField",
      "nullable": true
    },
    "auditReason": {
      "type": "CharField",
      "nullable": true
    },
    "currency": {
      "type": "CharField",
      "nullable": true
    },
    "totalAmount": {
      "type": "CharField",
      "nullable": true
    },
    "paidAmount": {
      "type": "CharField",
      "nullable": true
    },
    "unpaidAmount": {
      "type": "CharField",
      "nullable": true
    },
    "payment_record": {
      "type": "TextField",
      "nullable": true
    },
    "state": {
      "type": "CharField",
      "nullable": true
    },
    "district": {
      "type": "CharField",
      "nullable": true
    },
    "pincode": {
      "type": "CharField",
      "nullable": true
    },
    "payment": {
      "type": "TextField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "lostReason": {
      "type": "TextField",
      "nullable": true
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "lastModify": {
      "type": "JSONField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ConvertedLeads
Table: home_convertedleads

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| cpn | cpn | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_convertedleads",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "cpn": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## LeadDoc
Table: home_leaddoc

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| crf | crf | JSONField | false |  |  | false |
| jif | jif | JSONField | false |  |  | false |
| questionnaire | questionnaire | JSONField | false |  |  | false |
| workbook | workbook | JSONField | false |  |  | false |
| pca | pca | JSONField | false |  |  | false |
| ptf | ptf | JSONField | false |  |  | false |
| proof | proof | JSONField | false |  |  | false |
| signature | signature | JSONField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_leaddoc",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "crf": {
      "type": "JSONField",
      "nullable": false
    },
    "jif": {
      "type": "JSONField",
      "nullable": false
    },
    "questionnaire": {
      "type": "JSONField",
      "nullable": false
    },
    "workbook": {
      "type": "JSONField",
      "nullable": false
    },
    "pca": {
      "type": "JSONField",
      "nullable": false
    },
    "ptf": {
      "type": "JSONField",
      "nullable": false
    },
    "proof": {
      "type": "JSONField",
      "nullable": false
    },
    "signature": {
      "type": "JSONField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainingLeads
Table: home_trainingleads

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| student | student | IntegerField | true |  |  | false |
| batch | batch | IntegerField | true |  |  | false |
| batchNo | batchNo | CharField | true |  |  | false |
| uid | uid | CharField | true |  |  | false |
| exam | exam | IntegerField | true |  |  | false |
| result | result | IntegerField | true |  |  | false |
| certificate | certificate | IntegerField | true |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainingleads",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "student": {
      "type": "IntegerField",
      "nullable": true
    },
    "batch": {
      "type": "IntegerField",
      "nullable": true
    },
    "batchNo": {
      "type": "CharField",
      "nullable": true
    },
    "uid": {
      "type": "CharField",
      "nullable": true
    },
    "exam": {
      "type": "IntegerField",
      "nullable": true
    },
    "result": {
      "type": "IntegerField",
      "nullable": true
    },
    "certificate": {
      "type": "IntegerField",
      "nullable": true
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Certificate
Table: home_certificate

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| student | student_id | ForeignKey | false | ForeignKey | home.Leads | false |
| batchNo | batchNo | CharField | true |  |  | false |
| uid | uid | CharField | true |  |  | false |
| courseType | courseType | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| code | code | CharField | true |  |  | false |
| courseNo | courseNo | CharField | true |  |  | false |
| certificateNo | certificateNo | CharField | true |  |  | false |
| certificateLoc | certificateLoc | CharField | true |  |  | false |
| issueDate | issueDate | DateField | true |  |  | false |
| status | status | CharField | true |  |  | false |
| statusRecord | statusRecord | CharField | true |  |  | false |
| lastChangeDate | lastChangeDate | DateField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- student: ForeignKey -> home.Leads

### Foreign Keys
- student -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_certificate",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "student": {
      "type": "ForeignKey",
      "nullable": false
    },
    "batchNo": {
      "type": "CharField",
      "nullable": true
    },
    "uid": {
      "type": "CharField",
      "nullable": true
    },
    "courseType": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "code": {
      "type": "CharField",
      "nullable": true
    },
    "courseNo": {
      "type": "CharField",
      "nullable": true
    },
    "certificateNo": {
      "type": "CharField",
      "nullable": true
    },
    "certificateLoc": {
      "type": "CharField",
      "nullable": true
    },
    "issueDate": {
      "type": "DateField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": true
    },
    "statusRecord": {
      "type": "CharField",
      "nullable": true
    },
    "lastChangeDate": {
      "type": "DateField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## DispatchTracker
Table: home_dispatchtracker

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| dispatchDate | dispatchDate | DateField | true |  |  | false |
| trackingId | trackingId | CharField | true |  |  | false |
| courseNo | courseNo | CharField | true |  |  | false |
| courseDate | courseDate | CharField | true |  |  | false |
| certificateNo | certificateNo | CharField | true |  |  | false |
| associateName | associateName | CharField | true |  |  | false |
| location | location | CharField | true |  |  | false |
| comment | comment | CharField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_dispatchtracker",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "dispatchDate": {
      "type": "DateField",
      "nullable": true
    },
    "trackingId": {
      "type": "CharField",
      "nullable": true
    },
    "courseNo": {
      "type": "CharField",
      "nullable": true
    },
    "courseDate": {
      "type": "CharField",
      "nullable": true
    },
    "certificateNo": {
      "type": "CharField",
      "nullable": true
    },
    "associateName": {
      "type": "CharField",
      "nullable": true
    },
    "location": {
      "type": "CharField",
      "nullable": true
    },
    "comment": {
      "type": "CharField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainingStatus
Table: home_trainingstatus

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| candidate_name | candidate_name | CharField | true |  |  | false |
| certificate_no | certificate_no | CharField | true |  |  | false |
| certificate_awarded | certificate_awarded | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| course_no | course_no | CharField | true |  |  | false |
| course_date_from | course_date_from | DateField | true |  |  | false |
| course_to_date | course_to_date | DateField | true |  |  | false |
| original_issue_dt | original_issue_dt | DateField | true |  |  | false |
| uid | uid | CharField | true |  |  | false |
| cqi_irca_course_no | cqi_irca_course_no | CharField | true |  |  | false |
| country | country | CharField | true |  |  | false |
| qr_code | qr_code | FileField | true |  |  | false |
| encrypted_id | encrypted_id | CharField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainingstatus",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "candidate_name": {
      "type": "CharField",
      "nullable": true
    },
    "certificate_no": {
      "type": "CharField",
      "nullable": true
    },
    "certificate_awarded": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "course_no": {
      "type": "CharField",
      "nullable": true
    },
    "course_date_from": {
      "type": "DateField",
      "nullable": true
    },
    "course_to_date": {
      "type": "DateField",
      "nullable": true
    },
    "original_issue_dt": {
      "type": "DateField",
      "nullable": true
    },
    "uid": {
      "type": "CharField",
      "nullable": true
    },
    "cqi_irca_course_no": {
      "type": "CharField",
      "nullable": true
    },
    "country": {
      "type": "CharField",
      "nullable": true
    },
    "qr_code": {
      "type": "FileField",
      "nullable": true
    },
    "encrypted_id": {
      "type": "CharField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Exam
Table: home_exam

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| trainer | trainer | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| student | student | CharField | true |  |  | false |
| startDate | startDate | DateField | true |  |  | false |
| start_timing | start_timing | TimeField | true |  |  | false |
| end_timing | end_timing | TimeField | true |  |  | false |
| language | language | CharField | true |  |  | false |
| monitor | monitor | CharField | true |  |  | false |
| type | type | CharField | true |  |  | false |
| subType | subType | CharField | true |  |  | false |
| examGuide | examGuide | JSONField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_exam",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "trainer": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "student": {
      "type": "CharField",
      "nullable": true
    },
    "startDate": {
      "type": "DateField",
      "nullable": true
    },
    "start_timing": {
      "type": "TimeField",
      "nullable": true
    },
    "end_timing": {
      "type": "TimeField",
      "nullable": true
    },
    "language": {
      "type": "CharField",
      "nullable": true
    },
    "monitor": {
      "type": "CharField",
      "nullable": true
    },
    "type": {
      "type": "CharField",
      "nullable": true
    },
    "subType": {
      "type": "CharField",
      "nullable": true
    },
    "examGuide": {
      "type": "JSONField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ExamResult
Table: home_examresult

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| student | student_id | ForeignKey | false | ForeignKey | home.Leads | false |
| batchNo | batchNo | CharField | true |  |  | false |
| uid | uid | CharField | true |  |  | false |
| examType | examType | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| type | type | CharField | true |  |  | false |
| subType | subType | CharField | true |  |  | false |
| marksRecord | marksRecord | TextField | true |  |  | false |
| status | status | CharField | true |  |  | false |
| examSheet | examSheet | CharField | true |  |  | false |
| resultLoc | resultLoc | CharField | true |  |  | false |
| action | action | CharField | true |  |  | false |
| start_date | start_date | CharField | true |  |  | false |
| end_date | end_date | CharField | true |  |  | false |
| trainerName | trainerName | CharField | true |  |  | false |
| deligateName | deligateName | CharField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- student: ForeignKey -> home.Leads

### Foreign Keys
- student -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_examresult",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "student": {
      "type": "ForeignKey",
      "nullable": false
    },
    "batchNo": {
      "type": "CharField",
      "nullable": true
    },
    "uid": {
      "type": "CharField",
      "nullable": true
    },
    "examType": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "type": {
      "type": "CharField",
      "nullable": true
    },
    "subType": {
      "type": "CharField",
      "nullable": true
    },
    "marksRecord": {
      "type": "TextField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": true
    },
    "examSheet": {
      "type": "CharField",
      "nullable": true
    },
    "resultLoc": {
      "type": "CharField",
      "nullable": true
    },
    "action": {
      "type": "CharField",
      "nullable": true
    },
    "start_date": {
      "type": "CharField",
      "nullable": true
    },
    "end_date": {
      "type": "CharField",
      "nullable": true
    },
    "trainerName": {
      "type": "CharField",
      "nullable": true
    },
    "deligateName": {
      "type": "CharField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Standards
Table: home_standards

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| standardName | standardName | CharField | true |  |  | false |
| courseId | courseId | CharField | true |  |  | false |
| courseName | courseName | TextField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_standards",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "standardName": {
      "type": "CharField",
      "nullable": true
    },
    "courseId": {
      "type": "CharField",
      "nullable": true
    },
    "courseName": {
      "type": "TextField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Currency
Table: home_currency

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| name | name | CharField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_currency",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "name": {
      "type": "CharField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ServiceProvider
Table: home_serviceprovider

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| serviceType | serviceType | JSONField | false |  |  | false |
| name | name | CharField | true |  |  | false |
| email | email | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| company | company | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| module | module | CharField | true |  |  | false |
| category | category | CharField | true |  |  | false |
| country | country | CharField | true |  |  | false |
| state | state | CharField | true |  |  | false |
| currency | currency | CharField | true |  |  | false |
| createdBy | createdBy | CharField | true |  |  | false |
| attachments | attachments | CharField | true |  |  | false |
| gst | gst | CharField | true |  |  | false |
| rates | rates | TextField | true |  |  | false |
| raRate | raRate | JSONField | false |  |  | false |
| msbRate | msbRate | JSONField | false |  |  | false |
| satelliteRate | satelliteRate | JSONField | false |  |  | false |
| auditorRate | auditorRate | JSONField | false |  |  | false |
| tutorRate | tutorRate | JSONField | false |  |  | false |
| assessorZedRate | assessorZedRate | JSONField | false |  |  | false |
| cdrRate | cdrRate | JSONField | false |  |  | false |
| surveyorRate | surveyorRate | JSONField | false |  |  | false |
| ipZedRate | ipZedRate | JSONField | false |  |  | false |
| cdr | cdr | TextField | true |  |  | false |
| RAType | RAType | TextField | true |  |  | false |
| working | working | IntegerField | false |  |  | false |
| websiteRA | websiteRA | TextField | true |  |  | false |
| workingReason | workingReason | TextField | true |  |  | false |
| lastWorkingDate | lastWorkingDate | DateField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| address | address | TextField | true |  |  | false |
| formId | formId | TextField | true |  |  | false |
| password | password | TextField | true |  |  | false |
| language | language | TextField | true |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_serviceprovider",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "serviceType": {
      "type": "JSONField",
      "nullable": false
    },
    "name": {
      "type": "CharField",
      "nullable": true
    },
    "email": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "company": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "module": {
      "type": "CharField",
      "nullable": true
    },
    "category": {
      "type": "CharField",
      "nullable": true
    },
    "country": {
      "type": "CharField",
      "nullable": true
    },
    "state": {
      "type": "CharField",
      "nullable": true
    },
    "currency": {
      "type": "CharField",
      "nullable": true
    },
    "createdBy": {
      "type": "CharField",
      "nullable": true
    },
    "attachments": {
      "type": "CharField",
      "nullable": true
    },
    "gst": {
      "type": "CharField",
      "nullable": true
    },
    "rates": {
      "type": "TextField",
      "nullable": true
    },
    "raRate": {
      "type": "JSONField",
      "nullable": false
    },
    "msbRate": {
      "type": "JSONField",
      "nullable": false
    },
    "satelliteRate": {
      "type": "JSONField",
      "nullable": false
    },
    "auditorRate": {
      "type": "JSONField",
      "nullable": false
    },
    "tutorRate": {
      "type": "JSONField",
      "nullable": false
    },
    "assessorZedRate": {
      "type": "JSONField",
      "nullable": false
    },
    "cdrRate": {
      "type": "JSONField",
      "nullable": false
    },
    "surveyorRate": {
      "type": "JSONField",
      "nullable": false
    },
    "ipZedRate": {
      "type": "JSONField",
      "nullable": false
    },
    "cdr": {
      "type": "TextField",
      "nullable": true
    },
    "RAType": {
      "type": "TextField",
      "nullable": true
    },
    "working": {
      "type": "IntegerField",
      "nullable": false
    },
    "websiteRA": {
      "type": "TextField",
      "nullable": true
    },
    "workingReason": {
      "type": "TextField",
      "nullable": true
    },
    "lastWorkingDate": {
      "type": "DateField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "address": {
      "type": "TextField",
      "nullable": true
    },
    "formId": {
      "type": "TextField",
      "nullable": true
    },
    "password": {
      "type": "TextField",
      "nullable": true
    },
    "language": {
      "type": "TextField",
      "nullable": true
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## IPRates
Table: home_iprates

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| serviceProvider | serviceProvider_id | ForeignKey | false | ForeignKey | home.ServiceProvider | false |
| standard | standard | CharField | true |  |  | false |
| accreditation | accreditation | CharField | true |  |  | false |
| rates | rates | JSONField | false |  |  | false |
| status | status | IntegerField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- serviceProvider: ForeignKey -> home.ServiceProvider

### Foreign Keys
- serviceProvider -> home.ServiceProvider on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_iprates",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "serviceProvider": {
      "type": "ForeignKey",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "accreditation": {
      "type": "CharField",
      "nullable": true
    },
    "rates": {
      "type": "JSONField",
      "nullable": false
    },
    "status": {
      "type": "IntegerField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ProviderData
Table: home_providerdata

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| serviceProvider | serviceProvider_id | ForeignKey | false | ForeignKey | home.ServiceProvider | false |
| full_name | full_name | CharField | true |  |  | false |
| prefix | prefix | CharField | true |  |  | false |
| email | email | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| dob | dob | DateField | true |  |  | false |
| nationality | nationality | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| enroll | enroll | CharField | true |  |  | false |
| computerSkill | computerSkill | CharField | true |  |  | false |
| language_skills | language_skills | CharField | true |  |  | false |
| la_status | la_status | CharField | true |  |  | false |
| la_standard | la_standard | CharField | true |  |  | false |
| la_reg_no | la_reg_no | CharField | true |  |  | false |
| la_issue_date | la_issue_date | DateField | true |  |  | false |
| totalExperience | totalExperience | CharField | true |  |  | false |
| org | org | TextField | true |  |  | false |
| participate | participate | TextField | true |  |  | false |
| reviewer | reviewer | TextField | true |  |  | false |
| author | author | TextField | true |  |  | false |
| acknowledgment | acknowledgment | IntegerField | false |  |  | false |
| codesMatrix | codesMatrix | JSONField | false |  |  | false |
| role | role | JSONField | false |  |  | false |
| education | education | JSONField | false |  |  | false |
| experience | experience | JSONField | false |  |  | false |
| comm | comm | JSONField | false |  |  | false |
| perm | perm | JSONField | false |  |  | false |
| files | files | JSONField | false |  |  | false |
| status | status | IntegerField | false |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- serviceProvider: ForeignKey -> home.ServiceProvider

### Foreign Keys
- serviceProvider -> home.ServiceProvider on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_providerdata",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "serviceProvider": {
      "type": "ForeignKey",
      "nullable": false
    },
    "full_name": {
      "type": "CharField",
      "nullable": true
    },
    "prefix": {
      "type": "CharField",
      "nullable": true
    },
    "email": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "dob": {
      "type": "DateField",
      "nullable": true
    },
    "nationality": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "enroll": {
      "type": "CharField",
      "nullable": true
    },
    "computerSkill": {
      "type": "CharField",
      "nullable": true
    },
    "language_skills": {
      "type": "CharField",
      "nullable": true
    },
    "la_status": {
      "type": "CharField",
      "nullable": true
    },
    "la_standard": {
      "type": "CharField",
      "nullable": true
    },
    "la_reg_no": {
      "type": "CharField",
      "nullable": true
    },
    "la_issue_date": {
      "type": "DateField",
      "nullable": true
    },
    "totalExperience": {
      "type": "CharField",
      "nullable": true
    },
    "org": {
      "type": "TextField",
      "nullable": true
    },
    "participate": {
      "type": "TextField",
      "nullable": true
    },
    "reviewer": {
      "type": "TextField",
      "nullable": true
    },
    "author": {
      "type": "TextField",
      "nullable": true
    },
    "acknowledgment": {
      "type": "IntegerField",
      "nullable": false
    },
    "codesMatrix": {
      "type": "JSONField",
      "nullable": false
    },
    "role": {
      "type": "JSONField",
      "nullable": false
    },
    "education": {
      "type": "JSONField",
      "nullable": false
    },
    "experience": {
      "type": "JSONField",
      "nullable": false
    },
    "comm": {
      "type": "JSONField",
      "nullable": false
    },
    "perm": {
      "type": "JSONField",
      "nullable": false
    },
    "files": {
      "type": "JSONField",
      "nullable": false
    },
    "status": {
      "type": "IntegerField",
      "nullable": false
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Trainer
Table: home_trainer

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| name | name | CharField | true |  |  | false |
| email | email | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| where | where | CharField | true |  |  | false |
| language | language | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| formId | formId | CharField | true |  |  | false |
| country | country | CharField | true |  |  | false |
| currency | currency | CharField | true |  |  | false |
| rate | rate | CharField | true |  |  | false |
| status | status | IntegerField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainer",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "name": {
      "type": "CharField",
      "nullable": true
    },
    "email": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "where": {
      "type": "CharField",
      "nullable": true
    },
    "language": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "formId": {
      "type": "CharField",
      "nullable": true
    },
    "country": {
      "type": "CharField",
      "nullable": true
    },
    "currency": {
      "type": "CharField",
      "nullable": true
    },
    "rate": {
      "type": "CharField",
      "nullable": true
    },
    "status": {
      "type": "IntegerField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainerDocuments
Table: home_trainerdocuments

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| trainer | trainer_id | ForeignKey | false | ForeignKey | home.ServiceProvider | false |
| cv | cv | JSONField | false |  |  | false |
| auditor_certi | auditor_certi | JSONField | false |  |  | false |
| auditLog | auditLog | JSONField | false |  |  | false |
| trainingLog | trainingLog | JSONField | false |  |  | false |
| idProof | idProof | JSONField | false |  |  | false |
| qualificationCerti | qualificationCerti | JSONField | false |  |  | false |
| expCerti | expCerti | JSONField | false |  |  | false |
| cpdLog | cpdLog | JSONField | false |  |  | false |
| eSign | eSign | JSONField | false |  |  | false |
| others | others | JSONField | false |  |  | false |
| tof | tof | JSONField | false |  |  | false |
| tofVerify | tofVerify | JSONField | false |  |  | false |
| atr | atr | JSONField | false |  |  | false |
| atrVerify | atrVerify | JSONField | false |  |  | false |
| year | year | CharField | true |  |  | false |
| type | type | CharField | true |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- trainer: ForeignKey -> home.ServiceProvider

### Foreign Keys
- trainer -> home.ServiceProvider on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainerdocuments",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "trainer": {
      "type": "ForeignKey",
      "nullable": false
    },
    "cv": {
      "type": "JSONField",
      "nullable": false
    },
    "auditor_certi": {
      "type": "JSONField",
      "nullable": false
    },
    "auditLog": {
      "type": "JSONField",
      "nullable": false
    },
    "trainingLog": {
      "type": "JSONField",
      "nullable": false
    },
    "idProof": {
      "type": "JSONField",
      "nullable": false
    },
    "qualificationCerti": {
      "type": "JSONField",
      "nullable": false
    },
    "expCerti": {
      "type": "JSONField",
      "nullable": false
    },
    "cpdLog": {
      "type": "JSONField",
      "nullable": false
    },
    "eSign": {
      "type": "JSONField",
      "nullable": false
    },
    "others": {
      "type": "JSONField",
      "nullable": false
    },
    "tof": {
      "type": "JSONField",
      "nullable": false
    },
    "tofVerify": {
      "type": "JSONField",
      "nullable": false
    },
    "atr": {
      "type": "JSONField",
      "nullable": false
    },
    "atrVerify": {
      "type": "JSONField",
      "nullable": false
    },
    "year": {
      "type": "CharField",
      "nullable": true
    },
    "type": {
      "type": "CharField",
      "nullable": true
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainerStatus
Table: home_trainerstatus

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| trainer | trainer_id | ForeignKey | false | ForeignKey | home.ServiceProvider | false |
| standard | standard | CharField | true |  |  | false |
| status | status | CharField | true |  |  | false |
| working | working | IntegerField | true |  |  | false |
| workingReason | workingReason | TextField | true |  |  | false |
| tof | tof | JSONField | false |  |  | false |
| atr | atr | JSONField | false |  |  | false |
| lastWorkingDate | lastWorkingDate | DateField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |

### Relationships
- trainer: ForeignKey -> home.ServiceProvider

### Foreign Keys
- trainer -> home.ServiceProvider on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainerstatus",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "trainer": {
      "type": "ForeignKey",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": true
    },
    "working": {
      "type": "IntegerField",
      "nullable": true
    },
    "workingReason": {
      "type": "TextField",
      "nullable": true
    },
    "tof": {
      "type": "JSONField",
      "nullable": false
    },
    "atr": {
      "type": "JSONField",
      "nullable": false
    },
    "lastWorkingDate": {
      "type": "DateField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainingQuotation
Table: home_trainingquotation

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| corporate | corporate_id | ForeignKey | true | ForeignKey | home.ServiceProvider | false |
| quotationNo | quotationNo | CharField | true |  |  | false |
| template | template | CharField | true |  |  | false |
| currency | currency | CharField | true |  |  | false |
| address | address | CharField | true |  |  | false |
| quotationType | quotationType | CharField | true |  |  | false |
| revisedRef | revisedRef | CharField | true |  |  | false |
| documentPath | documentPath | TextField | true |  |  | false |
| proposal | proposal | TextField | true |  |  | false |
| tandc | tandc | TextField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- corporate: ForeignKey -> home.ServiceProvider

### Foreign Keys
- corporate -> home.ServiceProvider on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainingquotation",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "corporate": {
      "type": "ForeignKey",
      "nullable": true
    },
    "quotationNo": {
      "type": "CharField",
      "nullable": true
    },
    "template": {
      "type": "CharField",
      "nullable": true
    },
    "currency": {
      "type": "CharField",
      "nullable": true
    },
    "address": {
      "type": "CharField",
      "nullable": true
    },
    "quotationType": {
      "type": "CharField",
      "nullable": true
    },
    "revisedRef": {
      "type": "CharField",
      "nullable": true
    },
    "documentPath": {
      "type": "TextField",
      "nullable": true
    },
    "proposal": {
      "type": "TextField",
      "nullable": true
    },
    "tandc": {
      "type": "TextField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TrainingQuotationItems
Table: home_trainingquotationitems

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| quotationNo | quotationNo_id | ForeignKey | false | ForeignKey | home.TrainingQuotation | false |
| standard | standard | CharField | true |  |  | false |
| trainingType | trainingType | CharField | true |  |  | false |
| accrediation | accrediation | CharField | true |  |  | false |
| days | days | CharField | true |  |  | false |
| deligates | deligates | CharField | true |  |  | false |
| cost | cost | CharField | true |  |  | false |
| paidAmount | paidAmount | CharField | true |  |  | false |
| unpaidAmount | unpaidAmount | CharField | true |  |  | false |
| payment_record | payment_record | TextField | true |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- quotationNo: ForeignKey -> home.TrainingQuotation

### Foreign Keys
- quotationNo -> home.TrainingQuotation on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainingquotationitems",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "quotationNo": {
      "type": "ForeignKey",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "trainingType": {
      "type": "CharField",
      "nullable": true
    },
    "accrediation": {
      "type": "CharField",
      "nullable": true
    },
    "days": {
      "type": "CharField",
      "nullable": true
    },
    "deligates": {
      "type": "CharField",
      "nullable": true
    },
    "cost": {
      "type": "CharField",
      "nullable": true
    },
    "paidAmount": {
      "type": "CharField",
      "nullable": true
    },
    "unpaidAmount": {
      "type": "CharField",
      "nullable": true
    },
    "payment_record": {
      "type": "TextField",
      "nullable": true
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TenderDetails
Table: home_tenderdetails

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| tender_portal | tender_portal | CharField | false |  |  | false |
| organization_name | organization_name | CharField | false |  |  | false |
| tender_no | tender_no | CharField | false |  |  | false |
| tender_receiving_date | tender_receiving_date | DateField | false |  |  | false |
| tender_fee | tender_fee | DecimalField | false |  |  | false |
| website_registration_charges | website_registration_charges | DecimalField | false |  |  | false |
| emd_amount | emd_amount | DecimalField | false |  |  | false |
| emd_no | emd_no | CharField | false |  |  | false |
| mode_of_tender | mode_of_tender | CharField | false |  |  | false |
| standard | standard | CharField | true |  |  | false |
| tender_filling_date | tender_filling_date | DateField | false |  |  | false |
| tender_due_date | tender_due_date | DateField | false |  |  | false |
| tender_value | tender_value | DecimalField | false |  |  | false |
| quoted_value | quoted_value | DecimalField | false |  |  | false |
| tender_opening_date | tender_opening_date | DateField | false |  |  | false |
| ip | ip | CharField | true |  |  | false |
| current_status | current_status | CharField | false |  |  | false |
| enteredBy | enteredBy | CharField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| reason_of_lost | reason_of_lost | TextField | true |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| lastModify | lastModify | JSONField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_tenderdetails",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "tender_portal": {
      "type": "CharField",
      "nullable": false
    },
    "organization_name": {
      "type": "CharField",
      "nullable": false
    },
    "tender_no": {
      "type": "CharField",
      "nullable": false
    },
    "tender_receiving_date": {
      "type": "DateField",
      "nullable": false
    },
    "tender_fee": {
      "type": "DecimalField",
      "nullable": false
    },
    "website_registration_charges": {
      "type": "DecimalField",
      "nullable": false
    },
    "emd_amount": {
      "type": "DecimalField",
      "nullable": false
    },
    "emd_no": {
      "type": "CharField",
      "nullable": false
    },
    "mode_of_tender": {
      "type": "CharField",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "tender_filling_date": {
      "type": "DateField",
      "nullable": false
    },
    "tender_due_date": {
      "type": "DateField",
      "nullable": false
    },
    "tender_value": {
      "type": "DecimalField",
      "nullable": false
    },
    "quoted_value": {
      "type": "DecimalField",
      "nullable": false
    },
    "tender_opening_date": {
      "type": "DateField",
      "nullable": false
    },
    "ip": {
      "type": "CharField",
      "nullable": true
    },
    "current_status": {
      "type": "CharField",
      "nullable": false
    },
    "enteredBy": {
      "type": "CharField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "reason_of_lost": {
      "type": "TextField",
      "nullable": true
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "lastModify": {
      "type": "JSONField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## CertificationStep
Table: home_certificationstep

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | true | ForeignKey | home.Leads | false |
| tender | tender_id | ForeignKey | true | ForeignKey | home.TenderDetails | false |
| active | active | IntegerField | false |  |  | false |
| B001 | B001 | JSONField | false |  |  | false |
| B001C | B001C | JSONField | false |  |  | false |
| quotation | quotation | JSONField | false |  |  | false |
| B012 | B012 | JSONField | false |  |  | false |
| change_at | change_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads
- tender: ForeignKey -> home.TenderDetails

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE
- tender -> home.TenderDetails on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_certificationstep",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": true
    },
    "tender": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "B001": {
      "type": "JSONField",
      "nullable": false
    },
    "B001C": {
      "type": "JSONField",
      "nullable": false
    },
    "quotation": {
      "type": "JSONField",
      "nullable": false
    },
    "B012": {
      "type": "JSONField",
      "nullable": false
    },
    "change_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    }
  }
}
```

## B001Form
Table: home_b001form

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| temp_number | temp_number | TextField | true |  |  | false |
| header | header | JSONField | false |  |  | false |
| header_annex1 | header_annex1 | JSONField | false |  |  | false |
| header_annex2 | header_annex2 | JSONField | false |  |  | false |
| header_appendix1 | header_appendix1 | JSONField | false |  |  | false |
| CE_MARKING | CE_MARKING | JSONField | false |  |  | false |
| CERTIN | CERTIN | JSONField | false |  |  | false |
| EMS | EMS | JSONField | false |  |  | false |
| FSMS | FSMS | JSONField | false |  |  | false |
| OHSMS | OHSMS | JSONField | false |  |  | false |
| ISMS | ISMS | JSONField | false |  |  | false |
| PIMS | PIMS | JSONField | false |  |  | false |
| AIMS | AIMS | JSONField | false |  |  | false |
| BCMS | BCMS | JSONField | false |  |  | false |
| IT_SMS | IT_SMS | JSONField | false |  |  | false |
| ENMS | ENMS | JSONField | false |  |  | false |
| MDQMS | MDQMS | JSONField | false |  |  | false |
| FSSAI | FSSAI | JSONField | false |  |  | false |
| HACCP | HACCP | JSONField | false |  |  | false |
| footer | footer | JSONField | false |  |  | false |
| standard | standard | JSONField | false |  |  | false |
| password | password | CharField | true |  |  | false |
| b001_iso_status | b001_iso_status | CharField | true |  |  | false |
| b001_fssai_status | b001_fssai_status | CharField | true |  |  | false |
| b001_cemarking_status | b001_cemarking_status | CharField | true |  |  | false |
| b001_certin_status | b001_certin_status | CharField | true |  |  | false |
| status_reason | status_reason | JSONField | false |  |  | false |
| entered_by_content_type | entered_by_content_type_id | ForeignKey | true | ForeignKey | contenttypes.ContentType | false |
| entered_by_object_id | entered_by_object_id | PositiveIntegerField | true |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads
- entered_by_content_type: ForeignKey -> contenttypes.ContentType

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE
- entered_by_content_type -> contenttypes.ContentType on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_b001form",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "temp_number": {
      "type": "TextField",
      "nullable": true
    },
    "header": {
      "type": "JSONField",
      "nullable": false
    },
    "header_annex1": {
      "type": "JSONField",
      "nullable": false
    },
    "header_annex2": {
      "type": "JSONField",
      "nullable": false
    },
    "header_appendix1": {
      "type": "JSONField",
      "nullable": false
    },
    "CE_MARKING": {
      "type": "JSONField",
      "nullable": false
    },
    "CERTIN": {
      "type": "JSONField",
      "nullable": false
    },
    "EMS": {
      "type": "JSONField",
      "nullable": false
    },
    "FSMS": {
      "type": "JSONField",
      "nullable": false
    },
    "OHSMS": {
      "type": "JSONField",
      "nullable": false
    },
    "ISMS": {
      "type": "JSONField",
      "nullable": false
    },
    "PIMS": {
      "type": "JSONField",
      "nullable": false
    },
    "AIMS": {
      "type": "JSONField",
      "nullable": false
    },
    "BCMS": {
      "type": "JSONField",
      "nullable": false
    },
    "IT_SMS": {
      "type": "JSONField",
      "nullable": false
    },
    "ENMS": {
      "type": "JSONField",
      "nullable": false
    },
    "MDQMS": {
      "type": "JSONField",
      "nullable": false
    },
    "FSSAI": {
      "type": "JSONField",
      "nullable": false
    },
    "HACCP": {
      "type": "JSONField",
      "nullable": false
    },
    "footer": {
      "type": "JSONField",
      "nullable": false
    },
    "standard": {
      "type": "JSONField",
      "nullable": false
    },
    "password": {
      "type": "CharField",
      "nullable": true
    },
    "b001_iso_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001_fssai_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001_cemarking_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001_certin_status": {
      "type": "CharField",
      "nullable": true
    },
    "status_reason": {
      "type": "JSONField",
      "nullable": false
    },
    "entered_by_content_type": {
      "type": "ForeignKey",
      "nullable": true
    },
    "entered_by_object_id": {
      "type": "PositiveIntegerField",
      "nullable": true
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B001CForm
Table: home_b001cform

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| temp_number | temp_number | TextField | true |  |  | false |
| b001c_version | b001c_version | CharField | true |  |  | false |
| standard_key | standard_key | CharField | true |  |  | false |
| readonlyy | readonlyy | IntegerField | false |  |  | false |
| header | header | JSONField | false |  |  | false |
| header_annex1 | header_annex1 | JSONField | false |  |  | false |
| header_annex2 | header_annex2 | JSONField | false |  |  | false |
| header_appendix1 | header_appendix1 | JSONField | false |  |  | false |
| CE_MARKING | CE_MARKING | JSONField | false |  |  | false |
| CERTIN | CERTIN | JSONField | false |  |  | false |
| EMS | EMS | JSONField | false |  |  | false |
| FSMS | FSMS | JSONField | false |  |  | false |
| OHSMS | OHSMS | JSONField | false |  |  | false |
| ISMS | ISMS | JSONField | false |  |  | false |
| PIMS | PIMS | JSONField | false |  |  | false |
| AIMS | AIMS | JSONField | false |  |  | false |
| BCMS | BCMS | JSONField | false |  |  | false |
| IT_SMS | IT_SMS | JSONField | false |  |  | false |
| ENMS | ENMS | JSONField | false |  |  | false |
| MDQMS | MDQMS | JSONField | false |  |  | false |
| FSSAI | FSSAI | JSONField | false |  |  | false |
| HACCP | HACCP | JSONField | false |  |  | false |
| footer | footer | JSONField | false |  |  | false |
| standard | standard | JSONField | false |  |  | false |
| password | password | CharField | true |  |  | false |
| b001c_iso_status | b001c_iso_status | CharField | true |  |  | false |
| b001c_fssai_status | b001c_fssai_status | CharField | true |  |  | false |
| b001c_cemarking_status | b001c_cemarking_status | CharField | true |  |  | false |
| b001c_certin_status | b001c_certin_status | CharField | true |  |  | false |
| status_reason | status_reason | JSONField | false |  |  | false |
| entered_by_content_type | entered_by_content_type_id | ForeignKey | true | ForeignKey | contenttypes.ContentType | false |
| entered_by_object_id | entered_by_object_id | PositiveIntegerField | true |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads
- entered_by_content_type: ForeignKey -> contenttypes.ContentType

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE
- entered_by_content_type -> contenttypes.ContentType on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_b001cform",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "temp_number": {
      "type": "TextField",
      "nullable": true
    },
    "b001c_version": {
      "type": "CharField",
      "nullable": true
    },
    "standard_key": {
      "type": "CharField",
      "nullable": true
    },
    "readonlyy": {
      "type": "IntegerField",
      "nullable": false
    },
    "header": {
      "type": "JSONField",
      "nullable": false
    },
    "header_annex1": {
      "type": "JSONField",
      "nullable": false
    },
    "header_annex2": {
      "type": "JSONField",
      "nullable": false
    },
    "header_appendix1": {
      "type": "JSONField",
      "nullable": false
    },
    "CE_MARKING": {
      "type": "JSONField",
      "nullable": false
    },
    "CERTIN": {
      "type": "JSONField",
      "nullable": false
    },
    "EMS": {
      "type": "JSONField",
      "nullable": false
    },
    "FSMS": {
      "type": "JSONField",
      "nullable": false
    },
    "OHSMS": {
      "type": "JSONField",
      "nullable": false
    },
    "ISMS": {
      "type": "JSONField",
      "nullable": false
    },
    "PIMS": {
      "type": "JSONField",
      "nullable": false
    },
    "AIMS": {
      "type": "JSONField",
      "nullable": false
    },
    "BCMS": {
      "type": "JSONField",
      "nullable": false
    },
    "IT_SMS": {
      "type": "JSONField",
      "nullable": false
    },
    "ENMS": {
      "type": "JSONField",
      "nullable": false
    },
    "MDQMS": {
      "type": "JSONField",
      "nullable": false
    },
    "FSSAI": {
      "type": "JSONField",
      "nullable": false
    },
    "HACCP": {
      "type": "JSONField",
      "nullable": false
    },
    "footer": {
      "type": "JSONField",
      "nullable": false
    },
    "standard": {
      "type": "JSONField",
      "nullable": false
    },
    "password": {
      "type": "CharField",
      "nullable": true
    },
    "b001c_iso_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001c_fssai_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001c_cemarking_status": {
      "type": "CharField",
      "nullable": true
    },
    "b001c_certin_status": {
      "type": "CharField",
      "nullable": true
    },
    "status_reason": {
      "type": "JSONField",
      "nullable": false
    },
    "entered_by_content_type": {
      "type": "ForeignKey",
      "nullable": true
    },
    "entered_by_object_id": {
      "type": "PositiveIntegerField",
      "nullable": true
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Accreditation
Table: home_accreditation

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| name | name | CharField | false |  |  | true |
| active | active | IntegerField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- field_unique: ['name']

### JSON Mapping
```json
{
  "table_name": "home_accreditation",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "name": {
      "type": "CharField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    }
  }
}
```

## CodeMatrix
Table: home_codematrix

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| iafCode | iafCode | CharField | true |  |  | false |
| iafDesc | iafDesc | CharField | true |  |  | false |
| naceCode | naceCode | CharField | true |  |  | false |
| naceDesc | naceDesc | CharField | true |  |  | false |
| qms | qms | JSONField | false |  |  | false |
| qualification | qualification | JSONField | false |  |  | false |
| enteredBy | enteredBy_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- enteredBy: ForeignKey -> home.CustomUser

### Foreign Keys
- enteredBy -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_codematrix",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "iafCode": {
      "type": "CharField",
      "nullable": true
    },
    "iafDesc": {
      "type": "CharField",
      "nullable": true
    },
    "naceCode": {
      "type": "CharField",
      "nullable": true
    },
    "naceDesc": {
      "type": "CharField",
      "nullable": true
    },
    "qms": {
      "type": "JSONField",
      "nullable": false
    },
    "qualification": {
      "type": "JSONField",
      "nullable": false
    },
    "enteredBy": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## BCcode
Table: home_bccode

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| code | code | CharField | true |  |  | false |
| desc | desc | CharField | true |  |  | false |
| iafCode | iafCode | JSONField | false |  |  | false |
| naceCode | naceCode | JSONField | false |  |  | false |
| nace2Sectors | nace2Sectors | JSONField | true |  |  | false |
| ems | ems | CharField | true |  |  | false |
| ohsms | ohsms | CharField | true |  |  | false |
| bcCode | bcCode | CharField | true |  |  | false |
| commonOhsHazards | commonOhsHazards | TextField | true |  |  | false |
| knowledgeSkills | knowledgeSkills | TextField | true |  |  | false |
| commonEnvAspects | commonEnvAspects | TextField | true |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| enteredBy | enteredBy_id | ForeignKey | true | ForeignKey | home.CustomUser | false |

### Relationships
- enteredBy: ForeignKey -> home.CustomUser

### Foreign Keys
- enteredBy -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_bccode",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "code": {
      "type": "CharField",
      "nullable": true
    },
    "desc": {
      "type": "CharField",
      "nullable": true
    },
    "iafCode": {
      "type": "JSONField",
      "nullable": false
    },
    "naceCode": {
      "type": "JSONField",
      "nullable": false
    },
    "nace2Sectors": {
      "type": "JSONField",
      "nullable": true
    },
    "ems": {
      "type": "CharField",
      "nullable": true
    },
    "ohsms": {
      "type": "CharField",
      "nullable": true
    },
    "bcCode": {
      "type": "CharField",
      "nullable": true
    },
    "commonOhsHazards": {
      "type": "TextField",
      "nullable": true
    },
    "knowledgeSkills": {
      "type": "TextField",
      "nullable": true
    },
    "commonEnvAspects": {
      "type": "TextField",
      "nullable": true
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "enteredBy": {
      "type": "ForeignKey",
      "nullable": true
    }
  }
}
```

## ITScheme
Table: home_itscheme

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| standard | standard | CharField | true |  |  | false |
| accreditation | accreditation | JSONField | false |  |  | false |
| weightage | weightage | JSONField | false |  |  | false |
| knowledgeCode | knowledgeCode | JSONField | false |  |  | false |
| enteredBy | enteredBy_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- enteredBy: ForeignKey -> home.CustomUser

### Foreign Keys
- enteredBy -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_itscheme",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "accreditation": {
      "type": "JSONField",
      "nullable": false
    },
    "weightage": {
      "type": "JSONField",
      "nullable": false
    },
    "knowledgeCode": {
      "type": "JSONField",
      "nullable": false
    },
    "enteredBy": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Technical
Table: home_technical

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| standard | standard | JSONField | false |  |  | false |
| matrix | matrix | JSONField | false |  |  | false |
| enteredBy | enteredBy_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- enteredBy: ForeignKey -> home.CustomUser

### Foreign Keys
- enteredBy -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_technical",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "standard": {
      "type": "JSONField",
      "nullable": false
    },
    "matrix": {
      "type": "JSONField",
      "nullable": false
    },
    "enteredBy": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## FoodCluster
Table: home_foodcluster

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| cluster | cluster | CharField | true |  |  | false |
| category | category | JSONField | false |  |  | false |
| subMatrix | subMatrix | JSONField | false |  |  | false |
| weightage | weightage | JSONField | false |  |  | false |
| enteredBy | enteredBy_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- enteredBy: ForeignKey -> home.CustomUser

### Foreign Keys
- enteredBy -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_foodcluster",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "cluster": {
      "type": "CharField",
      "nullable": true
    },
    "category": {
      "type": "JSONField",
      "nullable": false
    },
    "subMatrix": {
      "type": "JSONField",
      "nullable": false
    },
    "weightage": {
      "type": "JSONField",
      "nullable": false
    },
    "enteredBy": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B012Form
Table: home_b012form

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | false | ForeignKey | home.Leads | false |
| enteredBy | enteredBy | CharField | true |  |  | false |
| temp_number | temp_number | CharField | true |  |  | false |
| lead_name | lead_name | CharField | true |  |  | false |
| company_name | company_name | CharField | true |  |  | false |
| location | location | CharField | true |  |  | false |
| management_standard | management_standard | CharField | true |  |  | false |
| std_type | std_type | CharField | false |  |  | false |
| iso | iso | TextField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| acknowledge | acknowledge | CharField | true |  |  | false |
| client_permanent_no | client_permanent_no | CharField | true |  |  | false |
| approximate_pra_date | approximate_pra_date | CharField | true |  |  | false |
| ra_date | ra_date | CharField | true |  |  | false |
| scope | scope | TextField | true |  |  | false |
| additional_scope_info | additional_scope_info | TextField | true |  |  | false |
| company_profile_quest_filled | company_profile_quest_filled | BooleanField | true |  |  | false |
| geo_location_within_accreditation | geo_location_within_accreditation | BooleanField | true |  |  | false |
| any_change_in_proposal | any_change_in_proposal | CharField | true |  |  | false |
| if_change_review_remarks | if_change_review_remarks | TextField | true |  |  | false |
| application_form_b002_filled | application_form_b002_filled | BooleanField | true |  |  | false |
| iaf_code_technical_area | iaf_code_technical_area | CharField | true |  |  | false |
| nace_02_code | nace_02_code | CharField | true |  |  | false |
| process_complexity | process_complexity | CharField | true |  |  | false |
| outsourced_process | outsourced_process | TextField | true |  |  | false |
| no_of_employees | no_of_employees | PositiveIntegerField | true |  |  | false |
| shifts_code | shifts_code | CharField | true |  |  | false |
| statutory_requirements | statutory_requirements | TextField | true |  |  | false |
| non_applicable_requirements | non_applicable_requirements | TextField | true |  |  | false |
| shift_exclusion_justification | shift_exclusion_justification | TextField | true |  |  | false |
| accreditation_available | accreditation_available | CharField | true |  |  | false |
| auditors_internal_external | auditors_internal_external | TextField | true |  |  | false |
| technical_expert_with_code | technical_expert_with_code | TextField | true |  |  | false |
| accepted_declined_status | accepted_declined_status | CharField | true |  |  | false |
| reason_for_declining | reason_for_declining | TextField | true |  |  | false |
| reason_communicated_to_client | reason_communicated_to_client | BooleanField | true |  |  | false |
| communication_mode | communication_mode | CharField | true |  |  | false |
| prior_audit_results | prior_audit_results | TextField | true |  |  | false |
| effective_personnel | effective_personnel | JSONField | false |  |  | false |
| reduction_justifications | reduction_justifications | JSONField | false |  |  | false |
| increase_justifications | increase_justifications | JSONField | false |  |  | false |
| ref_b001_questionaire_rating | ref_b001_questionaire_rating | CharField | true |  |  | false |
| auditor_integration_ref_iaf_md11 | auditor_integration_ref_iaf_md11 | CharField | true |  |  | false |
| total_synergy_ref_iaf_md11 | total_synergy_ref_iaf_md11 | CharField | true |  |  | false |
| manday_summary | manday_summary | JSONField | false |  |  | false |
| initial_mandays_split | initial_mandays_split | JSONField | false |  |  | false |
| quoted_mandays_split | quoted_mandays_split | JSONField | false |  |  | false |
| justification_and_calculation_notes | justification_and_calculation_notes | TextField | true |  |  | false |
| review_at_ho_by_name | review_at_ho_by_name | CharField | true |  |  | false |
| review_at_ho_date | review_at_ho_date | DateField | true |  |  | false |
| reviewer_code_complexity | reviewer_code_complexity | TextField | true |  |  | false |
| independent_verification_by_quality | independent_verification_by_quality | CharField | true |  |  | false |
| team_members | team_members | TextField | true |  |  | false |
| technical_expert | technical_expert | CharField | true |  |  | false |
| code_holders | code_holders | TextField | true |  |  | false |
| observer | observer | CharField | true |  |  | false |
| multi_site_organisation_info | multi_site_organisation_info | JSONField | false |  |  | false |
| audit_programme | audit_programme | JSONField | false |  |  | false |
| cycle_no | cycle_no | CharField | true |  |  | false |
| past_performance_review | past_performance_review | JSONField | false |  |  | false |
| certification_decision | certification_decision | CharField | true |  |  | false |
| remote_audit_analysis | remote_audit_analysis | JSONField | false |  |  | false |
| remote_other_reason | remote_other_reason | TextField | true |  |  | false |
| ict_for_remote_audit | ict_for_remote_audit | CharField | true |  |  | false |
| cr_panel_recommendation | cr_panel_recommendation | CharField | true |  |  | false |
| active | active | IntegerField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads

### Foreign Keys
- lead -> home.Leads on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_b012form",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": false
    },
    "enteredBy": {
      "type": "CharField",
      "nullable": true
    },
    "temp_number": {
      "type": "CharField",
      "nullable": true
    },
    "lead_name": {
      "type": "CharField",
      "nullable": true
    },
    "company_name": {
      "type": "CharField",
      "nullable": true
    },
    "location": {
      "type": "CharField",
      "nullable": true
    },
    "management_standard": {
      "type": "CharField",
      "nullable": true
    },
    "std_type": {
      "type": "CharField",
      "nullable": false
    },
    "iso": {
      "type": "TextField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "acknowledge": {
      "type": "CharField",
      "nullable": true
    },
    "client_permanent_no": {
      "type": "CharField",
      "nullable": true
    },
    "approximate_pra_date": {
      "type": "CharField",
      "nullable": true
    },
    "ra_date": {
      "type": "CharField",
      "nullable": true
    },
    "scope": {
      "type": "TextField",
      "nullable": true
    },
    "additional_scope_info": {
      "type": "TextField",
      "nullable": true
    },
    "company_profile_quest_filled": {
      "type": "BooleanField",
      "nullable": true
    },
    "geo_location_within_accreditation": {
      "type": "BooleanField",
      "nullable": true
    },
    "any_change_in_proposal": {
      "type": "CharField",
      "nullable": true
    },
    "if_change_review_remarks": {
      "type": "TextField",
      "nullable": true
    },
    "application_form_b002_filled": {
      "type": "BooleanField",
      "nullable": true
    },
    "iaf_code_technical_area": {
      "type": "CharField",
      "nullable": true
    },
    "nace_02_code": {
      "type": "CharField",
      "nullable": true
    },
    "process_complexity": {
      "type": "CharField",
      "nullable": true
    },
    "outsourced_process": {
      "type": "TextField",
      "nullable": true
    },
    "no_of_employees": {
      "type": "PositiveIntegerField",
      "nullable": true
    },
    "shifts_code": {
      "type": "CharField",
      "nullable": true
    },
    "statutory_requirements": {
      "type": "TextField",
      "nullable": true
    },
    "non_applicable_requirements": {
      "type": "TextField",
      "nullable": true
    },
    "shift_exclusion_justification": {
      "type": "TextField",
      "nullable": true
    },
    "accreditation_available": {
      "type": "CharField",
      "nullable": true
    },
    "auditors_internal_external": {
      "type": "TextField",
      "nullable": true
    },
    "technical_expert_with_code": {
      "type": "TextField",
      "nullable": true
    },
    "accepted_declined_status": {
      "type": "CharField",
      "nullable": true
    },
    "reason_for_declining": {
      "type": "TextField",
      "nullable": true
    },
    "reason_communicated_to_client": {
      "type": "BooleanField",
      "nullable": true
    },
    "communication_mode": {
      "type": "CharField",
      "nullable": true
    },
    "prior_audit_results": {
      "type": "TextField",
      "nullable": true
    },
    "effective_personnel": {
      "type": "JSONField",
      "nullable": false
    },
    "reduction_justifications": {
      "type": "JSONField",
      "nullable": false
    },
    "increase_justifications": {
      "type": "JSONField",
      "nullable": false
    },
    "ref_b001_questionaire_rating": {
      "type": "CharField",
      "nullable": true
    },
    "auditor_integration_ref_iaf_md11": {
      "type": "CharField",
      "nullable": true
    },
    "total_synergy_ref_iaf_md11": {
      "type": "CharField",
      "nullable": true
    },
    "manday_summary": {
      "type": "JSONField",
      "nullable": false
    },
    "initial_mandays_split": {
      "type": "JSONField",
      "nullable": false
    },
    "quoted_mandays_split": {
      "type": "JSONField",
      "nullable": false
    },
    "justification_and_calculation_notes": {
      "type": "TextField",
      "nullable": true
    },
    "review_at_ho_by_name": {
      "type": "CharField",
      "nullable": true
    },
    "review_at_ho_date": {
      "type": "DateField",
      "nullable": true
    },
    "reviewer_code_complexity": {
      "type": "TextField",
      "nullable": true
    },
    "independent_verification_by_quality": {
      "type": "CharField",
      "nullable": true
    },
    "team_members": {
      "type": "TextField",
      "nullable": true
    },
    "technical_expert": {
      "type": "CharField",
      "nullable": true
    },
    "code_holders": {
      "type": "TextField",
      "nullable": true
    },
    "observer": {
      "type": "CharField",
      "nullable": true
    },
    "multi_site_organisation_info": {
      "type": "JSONField",
      "nullable": false
    },
    "audit_programme": {
      "type": "JSONField",
      "nullable": false
    },
    "cycle_no": {
      "type": "CharField",
      "nullable": true
    },
    "past_performance_review": {
      "type": "JSONField",
      "nullable": false
    },
    "certification_decision": {
      "type": "CharField",
      "nullable": true
    },
    "remote_audit_analysis": {
      "type": "JSONField",
      "nullable": false
    },
    "remote_other_reason": {
      "type": "TextField",
      "nullable": true
    },
    "ict_for_remote_audit": {
      "type": "CharField",
      "nullable": true
    },
    "cr_panel_recommendation": {
      "type": "CharField",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    }
  }
}
```

## CertificationQuotationForm
Table: home_certificationquotationform

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | true | ForeignKey | home.Leads | false |
| tender | tender_id | ForeignKey | true | ForeignKey | home.TenderDetails | false |
| cpn_json | cpn_json | JSONField | false |  |  | false |
| quotation_type | quotation_type | CharField | true |  |  | false |
| reference_no | reference_no | CharField | true |  |  | false |
| quotation_json | quotation_json | JSONField | false |  |  | false |
| password | password | CharField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| word_file | word_file | FileField | true |  |  | false |
| pdf_file | pdf_file | FileField | true |  |  | false |
| signature_file | signature_file | FileField | true |  |  | false |
| stamp_file | stamp_file | FileField | true |  |  | false |
| client_signed_file | client_signed_file | FileField | true |  |  | false |
| status | status | IntegerField | true |  |  | false |
| enteredBy | enteredBy | CharField | true |  |  | false |
| last_modify | last_modify | JSONField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads
- tender: ForeignKey -> home.TenderDetails

### Foreign Keys
- lead -> home.Leads on_delete=SET_NULL
- tender -> home.TenderDetails on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_certificationquotationform",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": true
    },
    "tender": {
      "type": "ForeignKey",
      "nullable": true
    },
    "cpn_json": {
      "type": "JSONField",
      "nullable": false
    },
    "quotation_type": {
      "type": "CharField",
      "nullable": true
    },
    "reference_no": {
      "type": "CharField",
      "nullable": true
    },
    "quotation_json": {
      "type": "JSONField",
      "nullable": false
    },
    "password": {
      "type": "CharField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "word_file": {
      "type": "FileField",
      "nullable": true
    },
    "pdf_file": {
      "type": "FileField",
      "nullable": true
    },
    "signature_file": {
      "type": "FileField",
      "nullable": true
    },
    "stamp_file": {
      "type": "FileField",
      "nullable": true
    },
    "client_signed_file": {
      "type": "FileField",
      "nullable": true
    },
    "status": {
      "type": "IntegerField",
      "nullable": true
    },
    "enteredBy": {
      "type": "CharField",
      "nullable": true
    },
    "last_modify": {
      "type": "JSONField",
      "nullable": false
    }
  }
}
```

## CpnMaster
Table: home_cpnmaster

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| lead | lead_id | ForeignKey | true | ForeignKey | home.Leads | false |
| tender | tender_id | ForeignKey | true | ForeignKey | home.TenderDetails | false |
| number | number | CharField | false |  |  | true |
| is_used | is_used | BooleanField | false |  |  | false |

### Relationships
- lead: ForeignKey -> home.Leads
- tender: ForeignKey -> home.TenderDetails

### Foreign Keys
- lead -> home.Leads on_delete=SET_NULL
- tender -> home.TenderDetails on_delete=SET_NULL

### Unique Constraints
- field_unique: ['number']

### JSON Mapping
```json
{
  "table_name": "home_cpnmaster",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "lead": {
      "type": "ForeignKey",
      "nullable": true
    },
    "tender": {
      "type": "ForeignKey",
      "nullable": true
    },
    "number": {
      "type": "CharField",
      "nullable": false
    },
    "is_used": {
      "type": "BooleanField",
      "nullable": false
    }
  }
}
```

## CpnAssignment
Table: home_cpnassignment

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| standard | standard | CharField | false |  |  | false |
| quotation_type | quotation_type | CharField | true |  |  | false |
| main_cpn | main_cpn_id | ForeignKey | false | ForeignKey | home.CpnMaster | false |
| sub_number | sub_number | IntegerField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| active | active | IntegerField | false |  |  | false |
| enteredBy | enteredBy | CharField | true |  |  | false |

### Relationships
- main_cpn: ForeignKey -> home.CpnMaster

### Foreign Keys
- main_cpn -> home.CpnMaster on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_cpnassignment",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": false
    },
    "quotation_type": {
      "type": "CharField",
      "nullable": true
    },
    "main_cpn": {
      "type": "ForeignKey",
      "nullable": false
    },
    "sub_number": {
      "type": "IntegerField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "enteredBy": {
      "type": "CharField",
      "nullable": true
    }
  }
}
```

## ZED
Table: home_zed

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| certificationType | certificationType | CharField | true |  |  | false |
| zedId | zedId | CharField | true |  |  | false |
| unitAddress | unitAddress | TextField | true |  |  | false |
| udyamNumber | udyamNumber | CharField | true |  |  | false |
| registrationDate | registrationDate | CharField | true |  |  | false |
| state | state | CharField | true |  |  | false |
| district | district | CharField | true |  |  | false |
| desktopAssessor | desktopAssessor_id | ForeignKey | true | ForeignKey | home.ServiceProvider | false |
| desktopAssessorMenDays | desktopAssessorMenDays | CharField | true |  |  | false |
| siteAssessor | siteAssessor_id | ForeignKey | true | ForeignKey | home.ServiceProvider | false |
| siteAssessorMenDays | siteAssessorMenDays | CharField | true |  |  | false |
| coAssessor | coAssessor_id | ForeignKey | true | ForeignKey | home.ServiceProvider | false |
| coAssessorMenDays | coAssessorMenDays | CharField | true |  |  | false |
| fullName | fullName | CharField | true |  |  | false |
| phone | phone | CharField | true |  |  | false |
| email | email | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| enterpriseType | enterpriseType | CharField | true |  |  | false |
| modeOfAssessment | modeOfAssessment | CharField | true |  |  | false |
| saAssessmentDate | saAssessmentDate | CharField | true |  |  | false |
| certificationDate | certificationDate | CharField | true |  |  | false |
| ncCount | ncCount | CharField | true |  |  | false |
| totalPrice | totalPrice | FloatField | true |  |  | false |
| zedCharges | zedCharges | FloatField | true |  |  | false |
| travelCharges | travelCharges | FloatField | true |  |  | false |
| ipCharges | ipCharges | FloatField | true |  |  | false |
| netAmount | netAmount | FloatField | true |  |  | false |
| payback | payback | FloatField | true |  |  | false |
| ip | ip_id | ForeignKey | true | ForeignKey | home.ServiceProvider | false |
| active | active | IntegerField | false |  |  | false |
| status | status | IntegerField | false |  |  | false |
| statusTree | statusTree | JSONField | false |  |  | false |
| deactiveReason | deactiveReason | TextField | true |  |  | false |
| lastModify | lastModify | JSONField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- desktopAssessor: ForeignKey -> home.ServiceProvider
- siteAssessor: ForeignKey -> home.ServiceProvider
- coAssessor: ForeignKey -> home.ServiceProvider
- ip: ForeignKey -> home.ServiceProvider

### Foreign Keys
- desktopAssessor -> home.ServiceProvider on_delete=SET_NULL
- siteAssessor -> home.ServiceProvider on_delete=SET_NULL
- coAssessor -> home.ServiceProvider on_delete=SET_NULL
- ip -> home.ServiceProvider on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_zed",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "certificationType": {
      "type": "CharField",
      "nullable": true
    },
    "zedId": {
      "type": "CharField",
      "nullable": true
    },
    "unitAddress": {
      "type": "TextField",
      "nullable": true
    },
    "udyamNumber": {
      "type": "CharField",
      "nullable": true
    },
    "registrationDate": {
      "type": "CharField",
      "nullable": true
    },
    "state": {
      "type": "CharField",
      "nullable": true
    },
    "district": {
      "type": "CharField",
      "nullable": true
    },
    "desktopAssessor": {
      "type": "ForeignKey",
      "nullable": true
    },
    "desktopAssessorMenDays": {
      "type": "CharField",
      "nullable": true
    },
    "siteAssessor": {
      "type": "ForeignKey",
      "nullable": true
    },
    "siteAssessorMenDays": {
      "type": "CharField",
      "nullable": true
    },
    "coAssessor": {
      "type": "ForeignKey",
      "nullable": true
    },
    "coAssessorMenDays": {
      "type": "CharField",
      "nullable": true
    },
    "fullName": {
      "type": "CharField",
      "nullable": true
    },
    "phone": {
      "type": "CharField",
      "nullable": true
    },
    "email": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "enterpriseType": {
      "type": "CharField",
      "nullable": true
    },
    "modeOfAssessment": {
      "type": "CharField",
      "nullable": true
    },
    "saAssessmentDate": {
      "type": "CharField",
      "nullable": true
    },
    "certificationDate": {
      "type": "CharField",
      "nullable": true
    },
    "ncCount": {
      "type": "CharField",
      "nullable": true
    },
    "totalPrice": {
      "type": "FloatField",
      "nullable": true
    },
    "zedCharges": {
      "type": "FloatField",
      "nullable": true
    },
    "travelCharges": {
      "type": "FloatField",
      "nullable": true
    },
    "ipCharges": {
      "type": "FloatField",
      "nullable": true
    },
    "netAmount": {
      "type": "FloatField",
      "nullable": true
    },
    "payback": {
      "type": "FloatField",
      "nullable": true
    },
    "ip": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "IntegerField",
      "nullable": false
    },
    "status": {
      "type": "IntegerField",
      "nullable": false
    },
    "statusTree": {
      "type": "JSONField",
      "nullable": false
    },
    "deactiveReason": {
      "type": "TextField",
      "nullable": true
    },
    "lastModify": {
      "type": "JSONField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ZEDCharges
Table: home_zedcharges

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | AutoField | false |  |  | true |
| initial | initial | JSONField | false |  |  | false |
| surveillance | surveillance | JSONField | false |  |  | false |
| lastModify | lastModify | JSONField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_zedcharges",
  "fields": {
    "id": {
      "type": "AutoField",
      "nullable": false
    },
    "initial": {
      "type": "JSONField",
      "nullable": false
    },
    "surveillance": {
      "type": "JSONField",
      "nullable": false
    },
    "lastModify": {
      "type": "JSONField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditorCompetence
Table: home_auditorcompetence

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| auditor | auditor_id | ForeignKey | false | ForeignKey | home.CustomUser | false |
| heading | heading | CharField | false |  |  | false |
| content | content | TextField | false |  |  | false |
| date_added | date_added | DateTimeField | false |  |  | false |
| date_updated | date_updated | DateTimeField | false |  |  | false |

### Relationships
- auditor: ForeignKey -> home.CustomUser

### Foreign Keys
- auditor -> home.CustomUser on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_auditorcompetence",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "auditor": {
      "type": "ForeignKey",
      "nullable": false
    },
    "heading": {
      "type": "CharField",
      "nullable": false
    },
    "content": {
      "type": "TextField",
      "nullable": false
    },
    "date_added": {
      "type": "DateTimeField",
      "nullable": false
    },
    "date_updated": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditorApplication
Table: home_auditorapplication

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| applicant | applicant_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| public_token | public_token | UUIDField | false |  |  | true |
| full_name | full_name | CharField | false |  |  | false |
| email | email | CharField | false |  |  | true |
| phone | phone | CharField | false |  |  | false |
| date_of_birth | date_of_birth | DateField | true |  |  | false |
| nationality | nationality | CharField | true |  |  | false |
| prefix | prefix | CharField | true |  |  | false |
| gender | gender | CharField | true |  |  | false |
| address | address | TextField | true |  |  | false |
| enrollment_status | enrollment_status | CharField | true |  |  | false |
| alternate_email | alternate_email | CharField | true |  |  | false |
| applying_roles | applying_roles | JSONField | false |  |  | false |
| language_skills | language_skills | JSONField | false |  |  | false |
| computer_skill | computer_skill | CharField | true |  |  | false |
| total_experience | total_experience | CharField | true |  |  | false |
| standards_applying_for | standards_applying_for | JSONField | false |  |  | false |
| technical_file_review | technical_file_review | JSONField | false |  |  | false |
| lead_auditor_certificates | lead_auditor_certificates | JSONField | false |  |  | false |
| other_relevant_experience | other_relevant_experience | TextField | true |  |  | false |
| declaration_confirmed | declaration_confirmed | BooleanField | false |  |  | false |
| signature_file | signature_file | FileField | true |  |  | false |
| signature_date | signature_date | DateField | true |  |  | false |
| form_schema_version | form_schema_version | CharField | false |  |  | false |
| status | status | CharField | false |  |  | false |
| public_submission_locked | public_submission_locked | BooleanField | false |  |  | false |
| submission_date | submission_date | DateTimeField | false |  |  | false |
| review_notes | review_notes | TextField | true |  |  | false |
| interview_notes | interview_notes | TextField | true |  |  | false |
| exam_notes | exam_notes | TextField | true |  |  | false |
| auditor_user_account | auditor_user_account_id | OneToOneField | true | OneToOneField | home.CustomUser | true |
| exam_session | exam_session_id | ForeignKey | true | ForeignKey | home.AuditorExamSession | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- applicant: ForeignKey -> home.CustomUser
- auditor_user_account: OneToOneField -> home.CustomUser
- exam_session: ForeignKey -> home.AuditorExamSession
- allocated_categories: ManyToManyField -> home.AuditorCodeCategory (through home_auditorcodeallocation)

### Foreign Keys
- applicant -> home.CustomUser on_delete=SET_NULL
- auditor_user_account -> home.CustomUser on_delete=CASCADE
- exam_session -> home.AuditorExamSession on_delete=SET_NULL

### Unique Constraints
- field_unique: ['public_token']
- field_unique: ['email']
- field_unique: ['auditor_user_account']

### JSON Mapping
```json
{
  "table_name": "home_auditorapplication",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "applicant": {
      "type": "ForeignKey",
      "nullable": true
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "full_name": {
      "type": "CharField",
      "nullable": false
    },
    "email": {
      "type": "CharField",
      "nullable": false
    },
    "phone": {
      "type": "CharField",
      "nullable": false
    },
    "date_of_birth": {
      "type": "DateField",
      "nullable": true
    },
    "nationality": {
      "type": "CharField",
      "nullable": true
    },
    "prefix": {
      "type": "CharField",
      "nullable": true
    },
    "gender": {
      "type": "CharField",
      "nullable": true
    },
    "address": {
      "type": "TextField",
      "nullable": true
    },
    "enrollment_status": {
      "type": "CharField",
      "nullable": true
    },
    "alternate_email": {
      "type": "CharField",
      "nullable": true
    },
    "applying_roles": {
      "type": "JSONField",
      "nullable": false
    },
    "language_skills": {
      "type": "JSONField",
      "nullable": false
    },
    "computer_skill": {
      "type": "CharField",
      "nullable": true
    },
    "total_experience": {
      "type": "CharField",
      "nullable": true
    },
    "standards_applying_for": {
      "type": "JSONField",
      "nullable": false
    },
    "technical_file_review": {
      "type": "JSONField",
      "nullable": false
    },
    "lead_auditor_certificates": {
      "type": "JSONField",
      "nullable": false
    },
    "other_relevant_experience": {
      "type": "TextField",
      "nullable": true
    },
    "declaration_confirmed": {
      "type": "BooleanField",
      "nullable": false
    },
    "signature_file": {
      "type": "FileField",
      "nullable": true
    },
    "signature_date": {
      "type": "DateField",
      "nullable": true
    },
    "form_schema_version": {
      "type": "CharField",
      "nullable": false
    },
    "status": {
      "type": "CharField",
      "nullable": false
    },
    "public_submission_locked": {
      "type": "BooleanField",
      "nullable": false
    },
    "submission_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "review_notes": {
      "type": "TextField",
      "nullable": true
    },
    "interview_notes": {
      "type": "TextField",
      "nullable": true
    },
    "exam_notes": {
      "type": "TextField",
      "nullable": true
    },
    "auditor_user_account": {
      "type": "OneToOneField",
      "nullable": true
    },
    "exam_session": {
      "type": "ForeignKey",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## LeadAuditorRegistration
Table: home_leadauditorregistration

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| status | status | CharField | true |  |  | false |
| standard | standard | CharField | true |  |  | false |
| reg_body | reg_body | CharField | true |  |  | false |
| certificate_no | certificate_no | CharField | true |  |  | false |
| issue_date | issue_date | DateField | true |  |  | false |
| industry_sector_approved | industry_sector_approved | TextField | true |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']

### JSON Mapping
```json
{
  "table_name": "home_leadauditorregistration",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "status": {
      "type": "CharField",
      "nullable": true
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "reg_body": {
      "type": "CharField",
      "nullable": true
    },
    "certificate_no": {
      "type": "CharField",
      "nullable": true
    },
    "issue_date": {
      "type": "DateField",
      "nullable": true
    },
    "industry_sector_approved": {
      "type": "TextField",
      "nullable": true
    }
  }
}
```

## EducationDetail
Table: home_educationdetail

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| qualification_level | qualification_level | CharField | false |  |  | false |
| year_of_completion | year_of_completion | CharField | true |  |  | false |
| duration | duration | CharField | true |  |  | false |
| relevant_subjects | relevant_subjects | CharField | true |  |  | false |
| college_university_institute | college_university_institute | CharField | true |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_educationdetail",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "qualification_level": {
      "type": "CharField",
      "nullable": false
    },
    "year_of_completion": {
      "type": "CharField",
      "nullable": true
    },
    "duration": {
      "type": "CharField",
      "nullable": true
    },
    "relevant_subjects": {
      "type": "CharField",
      "nullable": true
    },
    "college_university_institute": {
      "type": "CharField",
      "nullable": true
    }
  }
}
```

## WorkExperience
Table: home_workexperience

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| period | period | CharField | true |  |  | false |
| company_location | company_location | CharField | true |  |  | false |
| business_activity | business_activity | TextField | true |  |  | false |
| department_designation_duties | department_designation_duties | TextField | true |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_workexperience",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "period": {
      "type": "CharField",
      "nullable": true
    },
    "company_location": {
      "type": "CharField",
      "nullable": true
    },
    "business_activity": {
      "type": "TextField",
      "nullable": true
    },
    "department_designation_duties": {
      "type": "TextField",
      "nullable": true
    }
  }
}
```

## TrainingRecord
Table: home_trainingrecord

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| s_no | s_no | IntegerField | true |  |  | false |
| event_publication_name | event_publication_name | CharField | true |  |  | false |
| topics | topics | CharField | true |  |  | false |
| date | date | DateField | true |  |  | false |
| duration | duration | CharField | true |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_trainingrecord",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "s_no": {
      "type": "IntegerField",
      "nullable": true
    },
    "event_publication_name": {
      "type": "CharField",
      "nullable": true
    },
    "topics": {
      "type": "CharField",
      "nullable": true
    },
    "date": {
      "type": "DateField",
      "nullable": true
    },
    "duration": {
      "type": "CharField",
      "nullable": true
    }
  }
}
```

## AuditExperience
Table: home_auditexperience

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| standard | standard | CharField | true |  |  | false |
| no_of_audits_done | no_of_audits_done | IntegerField | false |  |  | false |
| remarks | remarks | TextField | true |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_auditexperience",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "standard": {
      "type": "CharField",
      "nullable": true
    },
    "no_of_audits_done": {
      "type": "IntegerField",
      "nullable": false
    },
    "remarks": {
      "type": "TextField",
      "nullable": true
    }
  }
}
```

## ApplicationDocument
Table: home_applicationdocument

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| document_type | document_type | CharField | false |  |  | false |
| file | file | FileField | false |  |  | false |
| uploaded_at | uploaded_at | DateTimeField | false |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_applicationdocument",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "document_type": {
      "type": "CharField",
      "nullable": false
    },
    "file": {
      "type": "FileField",
      "nullable": false
    },
    "uploaded_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditLog
Table: home_auditlog

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| audit_firm | audit_firm | CharField | false |  |  | false |
| start_date | start_date | DateField | false |  |  | false |
| end_date | end_date | DateField | false |  |  | false |
| hours_worked | hours_worked | IntegerField | false |  |  | false |
| description | description | TextField | true |  |  | false |
| document | document | FileField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_auditlog",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "audit_firm": {
      "type": "CharField",
      "nullable": false
    },
    "start_date": {
      "type": "DateField",
      "nullable": false
    },
    "end_date": {
      "type": "DateField",
      "nullable": false
    },
    "hours_worked": {
      "type": "IntegerField",
      "nullable": false
    },
    "description": {
      "type": "TextField",
      "nullable": true
    },
    "document": {
      "type": "FileField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ConsultancyLog
Table: home_consultancylog

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| consultancy_firm | consultancy_firm | CharField | false |  |  | false |
| start_date | start_date | DateField | false |  |  | false |
| end_date | end_date | DateField | false |  |  | false |
| hours_worked | hours_worked | IntegerField | false |  |  | false |
| description | description | TextField | true |  |  | false |
| document | document | FileField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_consultancylog",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "consultancy_firm": {
      "type": "CharField",
      "nullable": false
    },
    "start_date": {
      "type": "DateField",
      "nullable": false
    },
    "end_date": {
      "type": "DateField",
      "nullable": false
    },
    "hours_worked": {
      "type": "IntegerField",
      "nullable": false
    },
    "description": {
      "type": "TextField",
      "nullable": true
    },
    "document": {
      "type": "FileField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## MedicalAccidentalDeclaration
Table: home_medicalaccidentaldeclaration

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| has_medical_conditions | has_medical_conditions | BooleanField | false |  |  | false |
| medical_conditions_details | medical_conditions_details | TextField | true |  |  | false |
| has_accidents | has_accidents | BooleanField | false |  |  | false |
| accidents_details | accidents_details | TextField | true |  |  | false |
| declaration_accepted | declaration_accepted | BooleanField | false |  |  | false |
| accepted_date | accepted_date | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']

### JSON Mapping
```json
{
  "table_name": "home_medicalaccidentaldeclaration",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "has_medical_conditions": {
      "type": "BooleanField",
      "nullable": false
    },
    "medical_conditions_details": {
      "type": "TextField",
      "nullable": true
    },
    "has_accidents": {
      "type": "BooleanField",
      "nullable": false
    },
    "accidents_details": {
      "type": "TextField",
      "nullable": true
    },
    "declaration_accepted": {
      "type": "BooleanField",
      "nullable": false
    },
    "accepted_date": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B031Agreement
Table: home_b031agreement

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| public_token | public_token | UUIDField | false |  |  | true |
| status | status | CharField | false |  |  | false |
| original_agreement | original_agreement | FileField | true |  |  | false |
| original_annex_i | original_annex_i | FileField | true |  |  | false |
| original_annex_ii | original_annex_ii | FileField | true |  |  | false |
| applicant_signed_agreement | applicant_signed_agreement | FileField | true |  |  | false |
| applicant_signed_annex_i | applicant_signed_annex_i | FileField | true |  |  | false |
| applicant_signed_annex_ii | applicant_signed_annex_ii | FileField | true |  |  | false |
| final_agreement | final_agreement | FileField | true |  |  | false |
| final_annex_i | final_annex_i | FileField | true |  |  | false |
| final_annex_ii | final_annex_ii | FileField | true |  |  | false |
| applicant_email | applicant_email | CharField | true |  |  | false |
| sent_date | sent_date | DateTimeField | true |  |  | false |
| applicant_signed_date | applicant_signed_date | DateTimeField | true |  |  | false |
| final_signed_date | final_signed_date | DateTimeField | true |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']
- field_unique: ['public_token']

### JSON Mapping
```json
{
  "table_name": "home_b031agreement",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "status": {
      "type": "CharField",
      "nullable": false
    },
    "original_agreement": {
      "type": "FileField",
      "nullable": true
    },
    "original_annex_i": {
      "type": "FileField",
      "nullable": true
    },
    "original_annex_ii": {
      "type": "FileField",
      "nullable": true
    },
    "applicant_signed_agreement": {
      "type": "FileField",
      "nullable": true
    },
    "applicant_signed_annex_i": {
      "type": "FileField",
      "nullable": true
    },
    "applicant_signed_annex_ii": {
      "type": "FileField",
      "nullable": true
    },
    "final_agreement": {
      "type": "FileField",
      "nullable": true
    },
    "final_annex_i": {
      "type": "FileField",
      "nullable": true
    },
    "final_annex_ii": {
      "type": "FileField",
      "nullable": true
    },
    "applicant_email": {
      "type": "CharField",
      "nullable": true
    },
    "sent_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "applicant_signed_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "final_signed_date": {
      "type": "DateTimeField",
      "nullable": true
    }
  }
}
```

## B075Form
Table: home_b075form

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| public_token | public_token | UUIDField | false |  |  | true |
| applicant_email | applicant_email | CharField | false |  |  | false |
| reviewer_email | reviewer_email | CharField | true |  |  | false |
| form_data | form_data | JSONField | false |  |  | false |
| review_comments | review_comments | TextField | true |  |  | false |
| review_status | review_status | CharField | false |  |  | false |
| status | status | CharField | false |  |  | false |
| filled_date | filled_date | DateTimeField | true |  |  | false |
| reviewed_date | reviewed_date | DateTimeField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']
- field_unique: ['public_token']

### JSON Mapping
```json
{
  "table_name": "home_b075form",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "applicant_email": {
      "type": "CharField",
      "nullable": false
    },
    "reviewer_email": {
      "type": "CharField",
      "nullable": true
    },
    "form_data": {
      "type": "JSONField",
      "nullable": false
    },
    "review_comments": {
      "type": "TextField",
      "nullable": true
    },
    "review_status": {
      "type": "CharField",
      "nullable": false
    },
    "status": {
      "type": "CharField",
      "nullable": false
    },
    "filled_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "reviewed_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditorCredentials
Table: home_auditorcredentials

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| username | username | CharField | false |  |  | true |
| temporary_password | temporary_password | CharField | false |  |  | false |
| password_changed | password_changed | BooleanField | false |  |  | false |
| security_key | security_key | CharField | true |  |  | false |
| credentials_sent_date | credentials_sent_date | DateTimeField | false |  |  | false |
| first_login_date | first_login_date | DateTimeField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']
- field_unique: ['username']

### JSON Mapping
```json
{
  "table_name": "home_auditorcredentials",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "username": {
      "type": "CharField",
      "nullable": false
    },
    "temporary_password": {
      "type": "CharField",
      "nullable": false
    },
    "password_changed": {
      "type": "BooleanField",
      "nullable": false
    },
    "security_key": {
      "type": "CharField",
      "nullable": true
    },
    "credentials_sent_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "first_login_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditorCodeCategory
Table: home_auditorcodecategory

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| name | name | CharField | false |  |  | false |
| code | code | CharField | false |  |  | true |
| description | description | TextField | false |  |  | false |
| is_active | is_active | BooleanField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- field_unique: ['code']

### JSON Mapping
```json
{
  "table_name": "home_auditorcodecategory",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "name": {
      "type": "CharField",
      "nullable": false
    },
    "code": {
      "type": "CharField",
      "nullable": false
    },
    "description": {
      "type": "TextField",
      "nullable": false
    },
    "is_active": {
      "type": "BooleanField",
      "nullable": false
    }
  }
}
```

## AuditorCodeAllocation
Table: home_auditorcodeallocation

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | false | ForeignKey | home.AuditorApplication | false |
| category | category_id | ForeignKey | false | ForeignKey | home.AuditorCodeCategory | false |
| allocated_date | allocated_date | DateTimeField | false |  |  | false |
| allocated_by | allocated_by_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| is_active | is_active | BooleanField | false |  |  | false |
| deactivated_date | deactivated_date | DateTimeField | true |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication
- category: ForeignKey -> home.AuditorCodeCategory
- allocated_by: ForeignKey -> home.CustomUser

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE
- category -> home.AuditorCodeCategory on_delete=PROTECT
- allocated_by -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- unique_together: [['application', 'category']]

### JSON Mapping
```json
{
  "table_name": "home_auditorcodeallocation",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": false
    },
    "category": {
      "type": "ForeignKey",
      "nullable": false
    },
    "allocated_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "allocated_by": {
      "type": "ForeignKey",
      "nullable": true
    },
    "is_active": {
      "type": "BooleanField",
      "nullable": false
    },
    "deactivated_date": {
      "type": "DateTimeField",
      "nullable": true
    }
  }
}
```

## CodeAllocationReview
Table: home_codeallocationreview

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| reviewer_email_1 | reviewer_email_1 | CharField | false |  |  | false |
| reviewer_email_2 | reviewer_email_2 | CharField | false |  |  | false |
| selected_rows_data | selected_rows_data | JSONField | false |  |  | false |
| public_token | public_token | UUIDField | false |  |  | true |
| is_sent | is_sent | BooleanField | false |  |  | false |
| sent_date | sent_date | DateTimeField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']
- field_unique: ['public_token']

### JSON Mapping
```json
{
  "table_name": "home_codeallocationreview",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "reviewer_email_1": {
      "type": "CharField",
      "nullable": false
    },
    "reviewer_email_2": {
      "type": "CharField",
      "nullable": false
    },
    "selected_rows_data": {
      "type": "JSONField",
      "nullable": false
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "is_sent": {
      "type": "BooleanField",
      "nullable": false
    },
    "sent_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## TTAMeeting
Table: home_ttameeting

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| meeting_date | meeting_date | DateTimeField | true |  |  | false |
| meeting_link | meeting_link | CharField | false |  |  | false |
| meeting_platform | meeting_platform | CharField | false |  |  | false |
| meeting_notes | meeting_notes | TextField | false |  |  | false |
| is_completed | is_completed | BooleanField | false |  |  | false |
| completed_date | completed_date | DateTimeField | true |  |  | false |
| link_sent_date | link_sent_date | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']

### JSON Mapping
```json
{
  "table_name": "home_ttameeting",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "meeting_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "meeting_link": {
      "type": "CharField",
      "nullable": false
    },
    "meeting_platform": {
      "type": "CharField",
      "nullable": false
    },
    "meeting_notes": {
      "type": "TextField",
      "nullable": false
    },
    "is_completed": {
      "type": "BooleanField",
      "nullable": false
    },
    "completed_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "link_sent_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## EmpanelmentLetter
Table: home_empanelmentletter

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |
| letter_date | letter_date | DateField | true |  |  | false |
| empanelment_number | empanelment_number | CharField | false |  |  | true |
| letter_document | letter_document | FileField | true |  |  | false |
| sent_date | sent_date | DateTimeField | false |  |  | false |
| acknowledged_date | acknowledged_date | DateTimeField | true |  |  | false |
| is_acknowledged | is_acknowledged | BooleanField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['application']
- field_unique: ['empanelment_number']

### JSON Mapping
```json
{
  "table_name": "home_empanelmentletter",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    },
    "letter_date": {
      "type": "DateField",
      "nullable": true
    },
    "empanelment_number": {
      "type": "CharField",
      "nullable": false
    },
    "letter_document": {
      "type": "FileField",
      "nullable": true
    },
    "sent_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "acknowledged_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "is_acknowledged": {
      "type": "BooleanField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## WitnessReview
Table: home_witnessreview

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| public_token | public_token | UUIDField | false |  |  | true |
| witness_email | witness_email | CharField | false |  |  | false |
| witness_name | witness_name | CharField | false |  |  | false |
| form_data | form_data | JSONField | false |  |  | false |
| comments | comments | TextField | true |  |  | false |
| status | status | CharField | false |  |  | false |
| reviewed_date | reviewed_date | DateTimeField | true |  |  | false |
| link_sent_date | link_sent_date | DateTimeField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| application | application_id | OneToOneField | false | OneToOneField | home.AuditorApplication | true |

### Relationships
- application: OneToOneField -> home.AuditorApplication

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE

### Unique Constraints
- field_unique: ['public_token']
- field_unique: ['application']

### JSON Mapping
```json
{
  "table_name": "home_witnessreview",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "witness_email": {
      "type": "CharField",
      "nullable": false
    },
    "witness_name": {
      "type": "CharField",
      "nullable": false
    },
    "form_data": {
      "type": "JSONField",
      "nullable": false
    },
    "comments": {
      "type": "TextField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": false
    },
    "reviewed_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "link_sent_date": {
      "type": "DateTimeField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "application": {
      "type": "OneToOneField",
      "nullable": false
    }
  }
}
```

## ExamQuestion
Table: home_examquestion

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| question_text | question_text | TextField | false |  |  | false |
| question_type | question_type | CharField | false |  |  | false |
| category | category | CharField | false |  |  | false |
| option_a | option_a | CharField | false |  |  | false |
| option_b | option_b | CharField | false |  |  | false |
| option_c | option_c | CharField | false |  |  | false |
| option_d | option_d | CharField | false |  |  | false |
| correct_answer | correct_answer | CharField | true |  |  | false |
| true_false_answer | true_false_answer | CharField | true |  |  | false |
| marks | marks | IntegerField | false |  |  | false |
| is_active | is_active | BooleanField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- None

### Foreign Keys
- None

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_examquestion",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "question_text": {
      "type": "TextField",
      "nullable": false
    },
    "question_type": {
      "type": "CharField",
      "nullable": false
    },
    "category": {
      "type": "CharField",
      "nullable": false
    },
    "option_a": {
      "type": "CharField",
      "nullable": false
    },
    "option_b": {
      "type": "CharField",
      "nullable": false
    },
    "option_c": {
      "type": "CharField",
      "nullable": false
    },
    "option_d": {
      "type": "CharField",
      "nullable": false
    },
    "correct_answer": {
      "type": "CharField",
      "nullable": true
    },
    "true_false_answer": {
      "type": "CharField",
      "nullable": true
    },
    "marks": {
      "type": "IntegerField",
      "nullable": false
    },
    "is_active": {
      "type": "BooleanField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## AuditorExamSession
Table: home_auditorexamsession

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| application | application_id | ForeignKey | true | ForeignKey | home.AuditorApplication | false |
| attempt_number | attempt_number | IntegerField | false |  |  | false |
| exam_date | exam_date | DateTimeField | true |  |  | false |
| public_token | public_token | UUIDField | false |  |  | true |
| total_marks | total_marks | IntegerField | false |  |  | false |
| obtained_marks | obtained_marks | IntegerField | true |  |  | false |
| passing_marks | passing_marks | IntegerField | false |  |  | false |
| exam_link | exam_link | CharField | true |  |  | false |
| status | status | CharField | false |  |  | false |
| duration_minutes | duration_minutes | IntegerField | false |  |  | false |
| admin_override_status | admin_override_status | CharField | true |  |  | false |
| admin_override_reason | admin_override_reason | TextField | true |  |  | false |
| admin_override_by | admin_override_by_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| admin_override_at | admin_override_at | DateTimeField | true |  |  | false |
| started_at | started_at | DateTimeField | true |  |  | false |
| submitted_at | submitted_at | DateTimeField | true |  |  | false |
| evaluated_at | evaluated_at | DateTimeField | true |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |

### Relationships
- application: ForeignKey -> home.AuditorApplication
- admin_override_by: ForeignKey -> home.CustomUser

### Foreign Keys
- application -> home.AuditorApplication on_delete=CASCADE
- admin_override_by -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- field_unique: ['public_token']
- unique_together: [['application', 'attempt_number']]

### JSON Mapping
```json
{
  "table_name": "home_auditorexamsession",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "application": {
      "type": "ForeignKey",
      "nullable": true
    },
    "attempt_number": {
      "type": "IntegerField",
      "nullable": false
    },
    "exam_date": {
      "type": "DateTimeField",
      "nullable": true
    },
    "public_token": {
      "type": "UUIDField",
      "nullable": false
    },
    "total_marks": {
      "type": "IntegerField",
      "nullable": false
    },
    "obtained_marks": {
      "type": "IntegerField",
      "nullable": true
    },
    "passing_marks": {
      "type": "IntegerField",
      "nullable": false
    },
    "exam_link": {
      "type": "CharField",
      "nullable": true
    },
    "status": {
      "type": "CharField",
      "nullable": false
    },
    "duration_minutes": {
      "type": "IntegerField",
      "nullable": false
    },
    "admin_override_status": {
      "type": "CharField",
      "nullable": true
    },
    "admin_override_reason": {
      "type": "TextField",
      "nullable": true
    },
    "admin_override_by": {
      "type": "ForeignKey",
      "nullable": true
    },
    "admin_override_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "started_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "submitted_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "evaluated_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## ExamAnswer
Table: home_examanswer

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| exam_session | exam_session_id | ForeignKey | false | ForeignKey | home.AuditorExamSession | false |
| question | question_id | ForeignKey | false | ForeignKey | home.ExamQuestion | false |
| answer_text | answer_text | TextField | false |  |  | false |
| marks_obtained | marks_obtained | IntegerField | true |  |  | false |
| is_correct | is_correct | BooleanField | true |  |  | false |
| submitted_at | submitted_at | DateTimeField | false |  |  | false |

### Relationships
- exam_session: ForeignKey -> home.AuditorExamSession
- question: ForeignKey -> home.ExamQuestion

### Foreign Keys
- exam_session -> home.AuditorExamSession on_delete=CASCADE
- question -> home.ExamQuestion on_delete=PROTECT

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_examanswer",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "exam_session": {
      "type": "ForeignKey",
      "nullable": false
    },
    "question": {
      "type": "ForeignKey",
      "nullable": false
    },
    "answer_text": {
      "type": "TextField",
      "nullable": false
    },
    "marks_obtained": {
      "type": "IntegerField",
      "nullable": true
    },
    "is_correct": {
      "type": "BooleanField",
      "nullable": true
    },
    "submitted_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B019Form
Table: home_b019form

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| form_type | form_type | CharField | true |  |  | false |
| sa_cycle | sa_cycle | CharField | true |  |  | false |
| client_name | client_name | CharField | true |  |  | false |
| client_company_name | client_company_name | CharField | true |  |  | false |
| client_address | client_address | TextField | true |  |  | false |
| client_contact_no | client_contact_no | CharField | true |  |  | false |
| client_email | client_email | CharField | true |  |  | false |
| ref_no | ref_no | CharField | true |  |  | false |
| form_date | form_date | CharField | true |  |  | false |
| subject | subject | CharField | true |  |  | false |
| cpn_no | cpn_no | CharField | true |  |  | false |
| employee_strength_actual | employee_strength_actual | IntegerField | true |  |  | false |
| employee_strength_converted | employee_strength_converted | DecimalField | true |  |  | false |
| shift | shift | CharField | true |  |  | false |
| iaf_nace_code | iaf_nace_code | CharField | true |  |  | false |
| accreditation | accreditation | CharField | true |  |  | false |
| audit_category | audit_category | CharField | true |  |  | false |
| audit_mode | audit_mode | CharField | true |  |  | false |
| start_datetime | start_datetime | DateTimeField | true |  |  | false |
| end_datetime | end_datetime | DateTimeField | true |  |  | false |
| audit_dates_text | audit_dates_text | CharField | true |  |  | false |
| man_day_distribution | man_day_distribution | JSONField | false |  |  | false |
| team_leader_name | team_leader_name | CharField | true |  |  | false |
| team_members | team_members | TextField | true |  |  | false |
| technical_expert | technical_expert | CharField | true |  |  | false |
| observer | observer | CharField | true |  |  | false |
| tm2 | tm2 | CharField | true |  |  | false |
| tm3 | tm3 | CharField | true |  |  | false |
| observers_roles | observers_roles | TextField | true |  |  | false |
| iaf_nace_holder_in_team | iaf_nace_holder_in_team | CharField | true |  |  | false |
| certificate_no | certificate_no | CharField | true |  |  | false |
| arn_no | arn_no | CharField | true |  |  | false |
| sa_programme_summary | sa_programme_summary | TextField | true |  |  | false |
| scope_for_audit | scope_for_audit | TextField | true |  |  | false |
| specific_requirement | specific_requirement | TextField | true |  |  | false |
| note | note | TextField | true |  |  | false |
| temporary_sites_to_visit | temporary_sites_to_visit | TextField | true |  |  | false |
| sa_programme_header | sa_programme_header | JSONField | false |  |  | false |
| sa_programme_checklist | sa_programme_checklist | JSONField | false |  |  | false |
| authorized_signatory_applicant | authorized_signatory_applicant | CharField | false |  |  | false |
| audit_team_lead_signature | audit_team_lead_signature | CharField | false |  |  | false |
| audit_team_member_signature | audit_team_member_signature | CharField | false |  |  | false |
| created_by | created_by_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |
| registration_audit_mandays | registration_audit_mandays | CharField | true |  |  | false |
| ra_surveillance_programme | ra_surveillance_programme | JSONField | false |  |  | false |
| public_link_token | public_link_token | CharField | true |  |  | true |
| mail_sent_at | mail_sent_at | DateTimeField | true |  |  | false |
| mail_sent_to | mail_sent_to | JSONField | false |  |  | false |

### Relationships
- created_by: ForeignKey -> home.CustomUser

### Foreign Keys
- created_by -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- field_unique: ['public_link_token']

### JSON Mapping
```json
{
  "table_name": "home_b019form",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "form_type": {
      "type": "CharField",
      "nullable": true
    },
    "sa_cycle": {
      "type": "CharField",
      "nullable": true
    },
    "client_name": {
      "type": "CharField",
      "nullable": true
    },
    "client_company_name": {
      "type": "CharField",
      "nullable": true
    },
    "client_address": {
      "type": "TextField",
      "nullable": true
    },
    "client_contact_no": {
      "type": "CharField",
      "nullable": true
    },
    "client_email": {
      "type": "CharField",
      "nullable": true
    },
    "ref_no": {
      "type": "CharField",
      "nullable": true
    },
    "form_date": {
      "type": "CharField",
      "nullable": true
    },
    "subject": {
      "type": "CharField",
      "nullable": true
    },
    "cpn_no": {
      "type": "CharField",
      "nullable": true
    },
    "employee_strength_actual": {
      "type": "IntegerField",
      "nullable": true
    },
    "employee_strength_converted": {
      "type": "DecimalField",
      "nullable": true
    },
    "shift": {
      "type": "CharField",
      "nullable": true
    },
    "iaf_nace_code": {
      "type": "CharField",
      "nullable": true
    },
    "accreditation": {
      "type": "CharField",
      "nullable": true
    },
    "audit_category": {
      "type": "CharField",
      "nullable": true
    },
    "audit_mode": {
      "type": "CharField",
      "nullable": true
    },
    "start_datetime": {
      "type": "DateTimeField",
      "nullable": true
    },
    "end_datetime": {
      "type": "DateTimeField",
      "nullable": true
    },
    "audit_dates_text": {
      "type": "CharField",
      "nullable": true
    },
    "man_day_distribution": {
      "type": "JSONField",
      "nullable": false
    },
    "team_leader_name": {
      "type": "CharField",
      "nullable": true
    },
    "team_members": {
      "type": "TextField",
      "nullable": true
    },
    "technical_expert": {
      "type": "CharField",
      "nullable": true
    },
    "observer": {
      "type": "CharField",
      "nullable": true
    },
    "tm2": {
      "type": "CharField",
      "nullable": true
    },
    "tm3": {
      "type": "CharField",
      "nullable": true
    },
    "observers_roles": {
      "type": "TextField",
      "nullable": true
    },
    "iaf_nace_holder_in_team": {
      "type": "CharField",
      "nullable": true
    },
    "certificate_no": {
      "type": "CharField",
      "nullable": true
    },
    "arn_no": {
      "type": "CharField",
      "nullable": true
    },
    "sa_programme_summary": {
      "type": "TextField",
      "nullable": true
    },
    "scope_for_audit": {
      "type": "TextField",
      "nullable": true
    },
    "specific_requirement": {
      "type": "TextField",
      "nullable": true
    },
    "note": {
      "type": "TextField",
      "nullable": true
    },
    "temporary_sites_to_visit": {
      "type": "TextField",
      "nullable": true
    },
    "sa_programme_header": {
      "type": "JSONField",
      "nullable": false
    },
    "sa_programme_checklist": {
      "type": "JSONField",
      "nullable": false
    },
    "authorized_signatory_applicant": {
      "type": "CharField",
      "nullable": false
    },
    "audit_team_lead_signature": {
      "type": "CharField",
      "nullable": false
    },
    "audit_team_member_signature": {
      "type": "CharField",
      "nullable": false
    },
    "created_by": {
      "type": "ForeignKey",
      "nullable": true
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "registration_audit_mandays": {
      "type": "CharField",
      "nullable": true
    },
    "ra_surveillance_programme": {
      "type": "JSONField",
      "nullable": false
    },
    "public_link_token": {
      "type": "CharField",
      "nullable": true
    },
    "mail_sent_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "mail_sent_to": {
      "type": "JSONField",
      "nullable": false
    }
  }
}
```

## NCRDetail
Table: home_ncrdetail

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| b019_form | b019_form_id | ForeignKey | false | ForeignKey | home.B019Form | false |
| ncr_reference | ncr_reference | CharField | false |  |  | false |
| details_of_non_conformity | details_of_non_conformity | TextField | false |  |  | false |
| management_standard_reference | management_standard_reference | CharField | false |  |  | false |

### Relationships
- b019_form: ForeignKey -> home.B019Form

### Foreign Keys
- b019_form -> home.B019Form on_delete=CASCADE

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_ncrdetail",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "b019_form": {
      "type": "ForeignKey",
      "nullable": false
    },
    "ncr_reference": {
      "type": "CharField",
      "nullable": false
    },
    "details_of_non_conformity": {
      "type": "TextField",
      "nullable": false
    },
    "management_standard_reference": {
      "type": "CharField",
      "nullable": false
    }
  }
}
```

## B019EnclosedDocument
Table: home_b019encloseddocument

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| b019_form | b019_form_id | ForeignKey | false | ForeignKey | home.B019Form | false |
| file | file | FileField | false |  |  | false |
| file_name | file_name | CharField | false |  |  | false |
| uploaded_by | uploaded_by_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| uploaded_at | uploaded_at | DateTimeField | false |  |  | false |

### Relationships
- b019_form: ForeignKey -> home.B019Form
- uploaded_by: ForeignKey -> home.CustomUser

### Foreign Keys
- b019_form -> home.B019Form on_delete=CASCADE
- uploaded_by -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- None

### JSON Mapping
```json
{
  "table_name": "home_b019encloseddocument",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "b019_form": {
      "type": "ForeignKey",
      "nullable": false
    },
    "file": {
      "type": "FileField",
      "nullable": false
    },
    "file_name": {
      "type": "CharField",
      "nullable": false
    },
    "uploaded_by": {
      "type": "ForeignKey",
      "nullable": true
    },
    "uploaded_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B019Acknowledgement
Table: home_b019acknowledgement

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| b019_form | b019_form_id | ForeignKey | false | ForeignKey | home.B019Form | false |
| recipient_email | recipient_email | CharField | false |  |  | false |
| recipient_name | recipient_name | CharField | false |  |  | false |
| recipient_type | recipient_type | CharField | false |  |  | false |
| acknowledged | acknowledged | BooleanField | false |  |  | false |
| acknowledged_at | acknowledged_at | DateTimeField | true |  |  | false |
| acknowledged_by_ip | acknowledged_by_ip | GenericIPAddressField | true |  |  | false |
| mail_sent_at | mail_sent_at | DateTimeField | false |  |  | false |

### Relationships
- b019_form: ForeignKey -> home.B019Form

### Foreign Keys
- b019_form -> home.B019Form on_delete=CASCADE

### Unique Constraints
- unique_together: [['b019_form', 'recipient_email', 'recipient_type']]

### JSON Mapping
```json
{
  "table_name": "home_b019acknowledgement",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "b019_form": {
      "type": "ForeignKey",
      "nullable": false
    },
    "recipient_email": {
      "type": "CharField",
      "nullable": false
    },
    "recipient_name": {
      "type": "CharField",
      "nullable": false
    },
    "recipient_type": {
      "type": "CharField",
      "nullable": false
    },
    "acknowledged": {
      "type": "BooleanField",
      "nullable": false
    },
    "acknowledged_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "acknowledged_by_ip": {
      "type": "GenericIPAddressField",
      "nullable": true
    },
    "mail_sent_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B004AuditPlan
Table: home_b004auditplan

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| prepared_on | prepared_on | DateField | true |  |  | false |
| company_name | company_name | CharField | true |  |  | false |
| address | address | TextField | true |  |  | false |
| multisite_address | multisite_address | TextField | true |  |  | false |
| temporary_sites_to_visit | temporary_sites_to_visit | TextField | true |  |  | false |
| coid | coid | CharField | true |  |  | false |
| cpn | cpn | CharField | true |  |  | false |
| arn | arn | CharField | true |  |  | false |
| operating_shifts | operating_shifts | CharField | true |  |  | false |
| ms_standards | ms_standards | CharField | true |  |  | false |
| opening_meeting | opening_meeting | DateTimeField | true |  |  | false |
| closing_meeting | closing_meeting | DateTimeField | true |  |  | false |
| client_representative | client_representative | CharField | true |  |  | false |
| audit_plan_man_day | audit_plan_man_day | CharField | true |  |  | false |
| audit_mode | audit_mode | CharField | true |  |  | false |
| ict_tools | ict_tools | CharField | true |  |  | false |
| audit_cycle | audit_cycle | CharField | true |  |  | false |
| spa_reason | spa_reason | TextField | true |  |  | false |
| audit_scope | audit_scope | TextField | true |  |  | false |
| team_leader | team_leader | CharField | true |  |  | false |
| co_auditors | co_auditors | TextField | true |  |  | false |
| technical_expert | technical_expert | CharField | true |  |  | false |
| audit_observer | audit_observer | TextField | true |  |  | false |
| audit_objectives | audit_objectives | JSONField | false |  |  | false |
| audit_schedule | audit_schedule | JSONField | false |  |  | false |
| legal_requirements | legal_requirements | TextField | true |  |  | false |
| lunch_arrangement_note | lunch_arrangement_note | TextField | true |  |  | false |
| official_language | official_language | CharField | true |  |  | false |
| multi_unit_note | multi_unit_note | TextField | true |  |  | false |
| night_shift_note | night_shift_note | TextField | true |  |  | false |
| attendance_note | attendance_note | TextField | true |  |  | false |
| special_notes | special_notes | TextField | true |  |  | false |
| prepared_by | prepared_by | CharField | true |  |  | false |
| public_link_token | public_link_token | CharField | true |  |  | true |
| created_by | created_by_id | ForeignKey | true | ForeignKey | home.CustomUser | false |
| active | active | BooleanField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- created_by: ForeignKey -> home.CustomUser

### Foreign Keys
- created_by -> home.CustomUser on_delete=SET_NULL

### Unique Constraints
- field_unique: ['public_link_token']

### JSON Mapping
```json
{
  "table_name": "home_b004auditplan",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "prepared_on": {
      "type": "DateField",
      "nullable": true
    },
    "company_name": {
      "type": "CharField",
      "nullable": true
    },
    "address": {
      "type": "TextField",
      "nullable": true
    },
    "multisite_address": {
      "type": "TextField",
      "nullable": true
    },
    "temporary_sites_to_visit": {
      "type": "TextField",
      "nullable": true
    },
    "coid": {
      "type": "CharField",
      "nullable": true
    },
    "cpn": {
      "type": "CharField",
      "nullable": true
    },
    "arn": {
      "type": "CharField",
      "nullable": true
    },
    "operating_shifts": {
      "type": "CharField",
      "nullable": true
    },
    "ms_standards": {
      "type": "CharField",
      "nullable": true
    },
    "opening_meeting": {
      "type": "DateTimeField",
      "nullable": true
    },
    "closing_meeting": {
      "type": "DateTimeField",
      "nullable": true
    },
    "client_representative": {
      "type": "CharField",
      "nullable": true
    },
    "audit_plan_man_day": {
      "type": "CharField",
      "nullable": true
    },
    "audit_mode": {
      "type": "CharField",
      "nullable": true
    },
    "ict_tools": {
      "type": "CharField",
      "nullable": true
    },
    "audit_cycle": {
      "type": "CharField",
      "nullable": true
    },
    "spa_reason": {
      "type": "TextField",
      "nullable": true
    },
    "audit_scope": {
      "type": "TextField",
      "nullable": true
    },
    "team_leader": {
      "type": "CharField",
      "nullable": true
    },
    "co_auditors": {
      "type": "TextField",
      "nullable": true
    },
    "technical_expert": {
      "type": "CharField",
      "nullable": true
    },
    "audit_observer": {
      "type": "TextField",
      "nullable": true
    },
    "audit_objectives": {
      "type": "JSONField",
      "nullable": false
    },
    "audit_schedule": {
      "type": "JSONField",
      "nullable": false
    },
    "legal_requirements": {
      "type": "TextField",
      "nullable": true
    },
    "lunch_arrangement_note": {
      "type": "TextField",
      "nullable": true
    },
    "official_language": {
      "type": "CharField",
      "nullable": true
    },
    "multi_unit_note": {
      "type": "TextField",
      "nullable": true
    },
    "night_shift_note": {
      "type": "TextField",
      "nullable": true
    },
    "attendance_note": {
      "type": "TextField",
      "nullable": true
    },
    "special_notes": {
      "type": "TextField",
      "nullable": true
    },
    "prepared_by": {
      "type": "CharField",
      "nullable": true
    },
    "public_link_token": {
      "type": "CharField",
      "nullable": true
    },
    "created_by": {
      "type": "ForeignKey",
      "nullable": true
    },
    "active": {
      "type": "BooleanField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## B004Acknowledgement
Table: home_b004acknowledgement

### Columns
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| b004_form | b004_form_id | ForeignKey | false | ForeignKey | home.B004AuditPlan | false |
| recipient_email | recipient_email | CharField | false |  |  | false |
| recipient_name | recipient_name | CharField | false |  |  | false |
| recipient_type | recipient_type | CharField | false |  |  | false |
| designation | designation | CharField | false |  |  | false |
| comments | comments | TextField | false |  |  | false |
| cc_emails | cc_emails | JSONField | false |  |  | false |
| acknowledged | acknowledged | BooleanField | false |  |  | false |
| acknowledged_at | acknowledged_at | DateTimeField | true |  |  | false |
| acknowledged_by_ip | acknowledged_by_ip | GenericIPAddressField | true |  |  | false |
| auto_acknowledged | auto_acknowledged | BooleanField | false |  |  | false |
| auto_ack_due_at | auto_ack_due_at | DateTimeField | true |  |  | false |
| mail_sent_at | mail_sent_at | DateTimeField | false |  |  | false |
| notification_sent_at | notification_sent_at | DateTimeField | true |  |  | false |
| notification_result | notification_result | JSONField | false |  |  | false |
| created_at | created_at | DateTimeField | false |  |  | false |
| updated_at | updated_at | DateTimeField | false |  |  | false |

### Relationships
- b004_form: ForeignKey -> home.B004AuditPlan

### Foreign Keys
- b004_form -> home.B004AuditPlan on_delete=CASCADE

### Unique Constraints
- unique_together: [['b004_form', 'recipient_email', 'recipient_type']]

### JSON Mapping
```json
{
  "table_name": "home_b004acknowledgement",
  "fields": {
    "id": {
      "type": "BigAutoField",
      "nullable": false
    },
    "b004_form": {
      "type": "ForeignKey",
      "nullable": false
    },
    "recipient_email": {
      "type": "CharField",
      "nullable": false
    },
    "recipient_name": {
      "type": "CharField",
      "nullable": false
    },
    "recipient_type": {
      "type": "CharField",
      "nullable": false
    },
    "designation": {
      "type": "CharField",
      "nullable": false
    },
    "comments": {
      "type": "TextField",
      "nullable": false
    },
    "cc_emails": {
      "type": "JSONField",
      "nullable": false
    },
    "acknowledged": {
      "type": "BooleanField",
      "nullable": false
    },
    "acknowledged_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "acknowledged_by_ip": {
      "type": "GenericIPAddressField",
      "nullable": true
    },
    "auto_acknowledged": {
      "type": "BooleanField",
      "nullable": false
    },
    "auto_ack_due_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "mail_sent_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "notification_sent_at": {
      "type": "DateTimeField",
      "nullable": true
    },
    "notification_result": {
      "type": "JSONField",
      "nullable": false
    },
    "created_at": {
      "type": "DateTimeField",
      "nullable": false
    },
    "updated_at": {
      "type": "DateTimeField",
      "nullable": false
    }
  }
}
```

## Auto-Created Through Tables

### home_customuser_groups
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| customuser | customuser_id | ForeignKey | false | ForeignKey | home.CustomUser | false |
| group | group_id | ForeignKey | false | ForeignKey | auth.Group | false |

Unique constraints:
- unique_together: [['customuser', 'group']]

### home_customuser_user_permissions
| Field | Column | Type | Nullable | Relation | Target | Unique |
| --- | --- | --- | --- | --- | --- | --- |
| id | id | BigAutoField | false |  |  | true |
| customuser | customuser_id | ForeignKey | false | ForeignKey | home.CustomUser | false |
| permission | permission_id | ForeignKey | false | ForeignKey | auth.Permission | false |

Unique constraints:
- unique_together: [['customuser', 'permission']]
