# Salesforce app: specification

Written 25 December 2026 from Salesforce's own guides. Nobody signed in, no server was run, and no answer from a real org was seen. Sources in brackets are Salesforce's PDFs, version 68.0 (Winter '27), under `https://resources.docs.salesforce.com/latest/latest/en-us/sfdc/pdf/`: [SOQL] `salesforce_soql_sosl.pdf`, [REST] `api_rest.pdf`, [OBJ] `object_reference.pdf`, [API] `apex_api.pdf`.

**Connector: Salesforce's own hosted MCP server `platform/sobject-all`** (`forcedotcom/mcp-hosted` at `7c962c7c`).

## Answers first

| Question | Answer |
|---|---|
| Is there an official one for records? | Yes, hosted by Salesforce. `salesforcecli/mcp`, the table's candidate, is for developers and now archived. |
| Could its tool list be read without an account? | **Not from Salesforce.** Its reference page refuses automated reading (403). Names and arguments come from a published capture (`troystaylor/SharingIsCaring` at `32fedd8d`); avnishyadav.com, 9 October 2026, lists the same 11 names, with matching arguments for the nine it details. |
| Is any argument in doubt? | One: avnishyadav.com saw `soqlQuery`'s argument shown as `q` in a client; both lists say `query`, which is used. |
| Is there a licence? | None for the tools' texts, so every description is our own and there is no LICENSE file. |
| Most used open-source one? | `tsmztech/mcp-server-salesforce` (MIT, 32,076 npm downloads in a month). 11 of its 15 tools are for developers: Apex, fields, permissions, logs. Not used. |
| How many tools? | **All 11.** |
| Does it take SOQL? | Yes, and SOSL. A real parser takes the part in section 2; the rest is refused by name. |

## 1. The tools

| Area | Tools |
|---|---|
| Look up | `getObjectSchema` `soqlQuery` `find` `getUserInfo` `listRecentSobjectRecords` `getRelatedRecords` |
| Change | `createSobjectRecord` `updateSobjectRecord` `updateRelatedRecord` |
| Delete | `deleteSobjectRecord` `deleteRelatedRecord` |

- **Objects:** Account, Contact, Lead, Opportunity, Case, Task, and User (read only), plus the case's own custom fields.
- **Covers** DTap's leads, contacts, accounts, cases and opportunities, and Claw-Eval's list and read of customers (an account with custom fields for tier and status).
- **The connector itself has no tool** to convert a lead, merge records or export a report. DTap has the first two, Claw-Eval the third.
- **Left out:** events, notes, products, campaigns, queues, record types, assignment and duplicate rules.

## 2. The rules

- **SOQL supported:** fields, parents' fields up to five up, one level of child subqueries, `COUNT SUM AVG MIN MAX COUNT_DISTINCT`, `FIELDS()`, `WHERE`, `IN (SELECT ...)`, `GROUP BY`, `HAVING`, `ORDER BY`, `LIMIT`, `OFFSET` to 2,000, calendar date literals [SOQL].
- **A subquery** must refer to the same object as the field before `IN`, only in `WHERE`, without a dot, and not inside an OR or NOT [SOQL].
- **A task's person** has `Who.FirstName`, `Who.LastName` and `Who.Email` [SOQL, OBJ].
- **SOQL refused by name:** `<>` (the guide lists only `!=`), `DISTINCT`, `AS`, `TYPEOF`, `USING SCOPE`, `WITH`, `FOR`, `UPDATE`, `ROLLUP`, `CUBE`, date functions, fiscal literals.
- **Comparing and sorting** ignore case. Empty values sort first, also with `DESC`. AND mixed with OR needs parentheses. Long texts such as Description cannot be filtered [SOQL].
- **Search** reads all fields and finds whole words; `acm*` finds beginnings. AND is the default. Reserved characters need a backslash: `O\'Brien` [SOQL].
- **A stage** sets the probability, forecast category, closed and won; the probability can be overridden. Expected revenue is amount times probability [OBJ].
- **A converted lead** is read only, and no change of status converts one [OBJ].
- **A task on a lead** cannot also be on an account, opportunity or case [OBJ].
- **Deleting an account** takes its contacts and opportunities with it. It fails when the account has a case, another owner's opportunity, or a won one [API].
- **Texts are trimmed**; too long, badly typed and unknown fields are errors with Salesforce's codes [API, OBJ].

## 3. The data a case supplies

Implied fields (closed, won, expected revenue, full name) are never in the data. Ids are 18 characters; a wrong ending is refused with the right one. This example loads:

```json
{
  "user": "005Dn0000000001IAA",
  "profile": "Standard User",
  "picklists": {"Case.Status": [{"value": "New", "default": true}, {"value": "Escalated"}, {"value": "Closed", "closed": true}]},
  "custom_fields": {"Account": [{"name": "Tier__c", "label": "Tier", "type": "picklist", "values": ["Gold", "Silver"]}]},
  "records": {
    "User": [
      {"Id": "005Dn0000000001IAA", "Username": "ana@example.com", "FirstName": "Ana", "LastName": "Reyes", "Email": "ana@example.com", "TimeZoneSidKey": "America/Chicago"}
    ],
    "Account": [
      {"Id": "001Dn0000000001IAA", "OwnerId": "005Dn0000000001IAA", "CreatedDate": "2026-02-03T15:00:00Z", "Name": "Example Foods", "Industry": "Retail", "AnnualRevenue": 1200000, "Tier__c": "Gold"}
    ],
    "Contact": [
      {"Id": "003Dn0000000001IAA", "OwnerId": "005Dn0000000001IAA", "CreatedDate": "2026-02-03T15:00:00Z", "FirstName": "Sam", "LastName": "Ortiz", "Email": "sam@foods.example", "AccountId": "001Dn0000000001IAA"}
    ],
    "Opportunity": [
      {"Id": "006Dn0000000001IAA", "OwnerId": "005Dn0000000001IAA", "CreatedDate": "2026-03-01T15:00:00Z", "Name": "Renewal", "AccountId": "001Dn0000000001IAA", "StageName": "Prospecting", "CloseDate": "2026-12-31", "Amount": 50000}
    ],
    "Case": [
      {"Id": "500Dn0000000001IAA", "OwnerId": "005Dn0000000001IAA", "CreatedDate": "2026-04-01T15:00:00Z", "CaseNumber": "00001001", "Subject": "Late delivery", "Status": "New", "Priority": "High", "AccountId": "001Dn0000000001IAA", "ContactId": "003Dn0000000001IAA"}
    ]
  }
}
```

**`picklists` must give `Lead.Status` when there are leads and `Case.Status` when there are cases**, with their default, converted and closed values. A case may also give `role`, and replace any other picklist.

## 4. Not documented, and the choice made

- **Standard picklist values** are those of Salesforce's help article 000004221 (1 July 2026), stage probabilities included. The stages' names and forecast categories are those of Salesforce's own repo `SalesforceFoundation/NPSP` at `f5072b44`. The article does not say which statuses close a case or convert a lead, so the data does.
- **Our choice in those lists:** Medium as a case's default priority, the lead sources as an account's sources, and that Completed closes a task.
- **Picklists are restricted.** Salesforce accepts unlisted values in most standard ones; here they are refused, and the error lists the valid ones.
- **Answers' form.** Queries, searches and errors have the REST API's form. The form of `getObjectSchema`, `getUserInfo`, `listRecentSobjectRecords` and of the answer to a change is our own.
- `!=` and `NOT IN` hold for an empty field; `<`, `>` and `LIKE` do not. Grouping tells upper from lower case.
- Without `ORDER BY`, records come by Id. More than 2,000 in one answer are refused, since no tool reads the next page.
- Weeks start on Sunday. "Now" is midnight in the person's time zone.
- A search ignores accents, does not read picklists, and puts records whose name matches first. In a search, `AND NOT`, parentheses, `OFFSET` and `IN NAME FIELDS` (or EMAIL, PHONE, SIDEBAR) are refused. Its `LIMIT` takes the first objects' records first.
- `FIELDS(ALL)` works without the `LIMIT 200` the guide asks for.
- `Who.Email` is the contact's or lead's; the reference speaks only of users and groups.
- A case made for a contact without an account gets the contact's account. A contact with cases cannot be deleted.
- A deleted record's tasks go with it; a task that is also about another record only loses its contact.
- The person sees and may change everything in the data: leave out what they may not see.
- Amounts are rounded to cents, probabilities to whole numbers.
