# Product scope and acceptance criteria

## Problem

A product owner of a small product reads feedback alone and between other tasks. Topics get mixed, the loudest review wins, and stories are written twice because nobody compared them with the backlog.

## Users

| User | What matters to them |
| --- | --- |
| **Product owner** (primary) | Less sorting, a ranking they can explain, full control over the backlog |
| **Developer** | Stories with testable criteria and a reason why they exist |
| **Person who gave feedback** | Their contact data and words do not end up in public issues |

## User stories

| ID | Story | Accepted when | Test in `tests/test_agent.py` |
| --- | --- | --- | --- |
| US-01 | As a product owner, I want feedback grouped by need, so that I see patterns instead of single voices. | Each review gets 1 to 3 themes from a fixed list; one single review does not create a need. | `unknown_theme_is_refused`, `one_single_voice` |
| US-02 | As a product owner, I want an explainable ranking, so that I can defend it. | Score = number of reviews × average severity; praise is not counted. | `score_is_count_times_severity` |
| US-03 | As a product owner, I want to see what is already in the backlog, so that I avoid duplicates. | A covered need shows the existing story and creates no draft. | `covered_need_creates_no_story` |
| US-04 | As a developer, I want testable stories, so that I know when I am done. | Drafts without the story format, with criteria that are not Given/When/Then or with vague words go back, at most 2 times. | `weak_story_goes_back`, `loop_ends` |
| US-05 | As a product owner, I want the last word, so that nothing enters the backlog without me. | The workflow stops before the export; the default is "Reject"; my edits are kept. | `workflow_stops`, `only_approved_stories` |
| US-06 | As a person who gave feedback, I want my data protected, so that I can speak openly. | Email, phone, links and user names are removed first; issues contain ids, not texts. | `contact_data_is_removed`, `no_review_text` |
| US-07 | As a product owner, I want to know when the agent is unsure, so that I can read these reviews myself. | Unusable model answers are retried once, then listed in the interface. | `unusable_model_answer` |

## Backlog

| Priority | Item | Why |
| --- | --- | --- |
| 1 | Measure a local model with `evals/run_evals.py` and compare it with the baseline | Without this number nobody knows if the model is worth it |
| 2 | First round with 5 to 8 real testers (parents or adults, not children directly) | The sample data is synthetic |
| 3 | Ask a second person to label the test reviews | One labeller means one opinion |
| 4 | Show when a covered need still gets many complaints | The existing story may not solve the problem |
| 5 | Find themes that are not in the list | New needs are hidden in "other" today |
| 6 | Keep the workflow state in a file instead of memory | A restart loses an open review |

## Not in scope

Automatic approval, collecting reviews from app stores, a roadmap, several users at the same time.
