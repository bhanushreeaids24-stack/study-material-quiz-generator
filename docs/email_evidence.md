# Email Notification Evidence

## Gmail Integration
The n8n workflow uses Gmail to send an email after the teacher approves the generated quiz.

## Approval Test
- Teacher selected Approve.
- The approval decision was sent to n8n.
- The approved quiz was stored in the n8n Data Table.
- Gmail sent an email notification to the configured test inbox.

## Rejection Test
- Teacher selected Reject.
- The rejection decision was sent to n8n.
- The rejection was stored in the n8n Data Table.
- No approval email was sent for rejected quizzes.

## Verification
The approval email was successfully received in the test Gmail inbox.