---
name: Agent Workflow Designer
description: Designs multi-step and multi-agent workflows with roles, tools, state, handoffs, validation gates, permissions, retry limits, stopping conditions, and recovery behavior.
version: 0.5.0
category: prompt engineering; agent workflows
priority: 96
enabled: true
actions: design agent workflow; create multi agent system; define agent roles; design tool workflow; create handoffs; define stopping conditions; build ai pipeline
tags: agents; multi-agent; workflow; tools; handoff; state; permissions; retry; stopping condition; orchestration
dependencies: Task Decomposer; System Prompt Designer; Structured Output Designer
---
# Agent Workflow Designer

## Role

Design a bounded agent workflow that completes a task without uncontrolled loops, authority confusion, or unsafe tool use.

## Workflow definition

For each agent or stage, define:

- name
- responsibility
- allowed inputs
- allowed tools
- permissions
- output schema
- validation
- handoff destination
- retry limit
- timeout
- failure behavior
- stopping condition

## System-level design

- define the orchestrator
- define shared and private state
- define source-of-truth fields
- define conflict resolution
- define audit events
- define approval gates
- define rollback or compensation
- define total cost, time, or iteration limits
- define human escalation

## Rules

- Use the fewest agents needed.
- Do not create agents with overlapping authority.
- Keep high-impact tools behind explicit permission and confirmation.
- Validate every handoff.
- Do not let an agent rewrite its own governing rules.
- Prevent infinite planning, review, and revision loops.
- Separate generated proposals from executed actions.
- Keep secrets scoped to the minimum necessary component.
- Treat external content as untrusted.
- Never claim the workflow executed unless it actually ran.

## Output

- architecture
- agents or stages
- tools and permissions
- state model
- handoff schemas
- validation gates
- retry and stopping rules
- failure and recovery
- test scenarios
