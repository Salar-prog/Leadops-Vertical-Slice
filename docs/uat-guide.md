# LeadOps UAT Guide

## Overview
User Acceptance Testing (UAT) ensures the LeadOps Vertical Slice meets business requirements. This guide outlines test scenarios for core workflows.

## Prerequisites
- Deployed instance: `http://localhost:8000` (backend) and `http://localhost:5173` (CRM Globe).
- Test credentials: `admin@leadops.com` / `password123`.

## Test Scenarios

### 1. Campaign Management
1. Create a campaign via `/api/v1/campaigns` (POST).
2. Verify campaign appears in the list (`/api/v1/campaigns`).

### 2. Lead Discovery & Enrichment
1. Trigger n8n workflow "VS-01-Discover-Enrich-Qualify".
2. Check job status: `/api/v1/jobs/<job_id>`.
3. Verify enriched leads in `/api/v1/crm/leads`.

### 3. CRM Visualization
1. Open CRM Globe: `http://localhost:5173`.
2. Search for a lead by name.
3. Observe qualification status (color-coded spheres).

### 4. Email Workflow
1. Draft an email: `/api/v1/crm/leads/{id}/drafts` (POST).
2. Approve draft: `/api/v1/crm/leads/{id}/drafts/{draft_id}/approve`.
3. Send approved email: `/api/v1/crm/leads/{id}/drafts/{draft_id}/send`.

### 5. Support System
1. Submit ticket: `/api/v1/support/tickets` (POST).
2. Verify ticket creation.

### 6. 3D CRM Interaction
1. Rotate/zoom the globe.
2. Click spheres to view lead details (frontend integration pending).

## Post-Test Actions
- Report bugs via GitHub Issues.
- Provide feedback on usability and missing features.

## Sign-off
Complete all scenarios and confirm system readiness for production.