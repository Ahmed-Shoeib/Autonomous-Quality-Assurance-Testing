"""Legacy task assertion definitions."""

RULES = {
    "LOGIN_PROTECTED": ("WF-01", "Valid login grants GET /api/tasks: 200"),
    "LOGOUT_REVOKES_SESSION": ("WF-01", "Old session after logout receives 401"),
    "TASK_PERSISTENCE": ("WF-02", "Saved incomplete task remains visible after reload"),
    "API_VALUES_MATCH": ("WF-02", "GET task: 200, with exact saved ID/title/owner/completed"),
    "DB_VALUES_MATCH": ("WF-02", "Database row matches saved ID/title/owner/completed"),
    "TASK_EDIT": ("WF-02", "Owner PATCH returns 200 and new title persists in API/DB/UI"),
    "TASK_DELETE": ("WF-02", "Owner DELETE returns 204; API 404, row absent, UI absent"),
    "OWNER_ONLY_EDIT": ("WF-03", "B PATCH of A's record: 403, saved values unchanged"),
    "OWNER_UI_ISOLATION": ("WF-03", "B cannot see or edit A's task in UI"),
}
