from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

class QbankLevel(models.Model):
    _name = "qbank.level"
    _description = "Question Level"
    _order = "sequence, name"

    name = fields.Char(string="Level Name", required=True, index=True)
    description = fields.Text(string="Description")
    status = fields.Selection(
        [
            ("active", "Active"),
            ("inactive", "Inactive"),
        ],
        string="Status",
        default="active",
        required=True,
        index=True,
    )
    sequence = fields.Integer(default=10, help="Control the display order")
    color = fields.Integer(string="Color Index")
    active = fields.Boolean(default=True, help="Uncheck to archive this level")

    # Optional relation hook if a questions module exists later
    question_count = fields.Integer(string="Questions", compute="_compute_question_count")

    _sql_constraints = [
        ("name_unique", "unique(name)", "Level name must be unique."),
    ]

    @api.constrains("name")
    def _check_name(self):
        for rec in self:
            if rec.name and len(rec.name) > 50:
                raise ValidationError(_("Level name must be 50 characters or fewer."))

    @api.constrains("description")
    def _check_description(self):
        for rec in self:
            if rec.description and len(rec.description) > 500:
                raise ValidationError(_("Description must be 500 characters or fewer."))

    @api.depends()
    def _compute_question_count(self):
        # Safe default: do nothing unless a questions model is available.
        # If later you add 'qbank.question', this will auto-count by level.
        try:
            Question = self.env["qbank.question"]
        except Exception:
            for rec in self:
                rec.question_count = 0
            return
        grouped = Question.read_group(
            [("level_id", "in", self.ids)],
            ["level_id"],
            ["level_id"],
        )
        count_map = {g["level_id"][0]: g["level_id_count"] for g in grouped}
        for rec in self:
            rec.question_count = count_map.get(rec.id, 0)