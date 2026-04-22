# -*- coding: utf-8 -*-
from odoo import models, fields, api

class PVCommission(models.Model):
    _name = 'almiyah.pv.commission'
    _description = 'Procès-Verbal de la Commission de Redressement'
    _order = 'date_pv desc'
    
    name = fields.Char(
        string="Numéro PV",
        required=True,
        readonly=True,
        copy=False,
        default='/'
    )
    
    reclamation_id = fields.Many2one(
        'crm.lead',
        string="Réclamation",
        required=True,
        domain=[('is_reclamation', '=', True), ('type_reclamation', '=', 'commercial')]
    )
    
    date_pv = fields.Date(
        string="Date du PV",
        default=fields.Date.context_today,
        required=True
    )
    
    membres_ids = fields.Many2many(
        'hr.employee',
        'pv_commission_employee_rel',
        'pv_id',
        'employee_id',
        string="Membres de la commission",
        required=True
    )
    
    president_id = fields.Many2one(
        'hr.employee',
        string="Président de la commission"
    )
    
    contenu = fields.Html(
        string="Contenu du PV",
        required=True
    )
    
    decision = fields.Selection([
        ('accepte', 'Réclamation acceptée'),
        ('refuse', 'Réclamation refusée'),
        ('partiel', 'Acceptée partiellement')
    ], string="Décision", required=True)
    
    montant_dedommagement = fields.Float(
        string="Montant de dédommagement (DA)"
    )
    
    observations = fields.Text(string="Observations")
    
    state = fields.Selection([
        ('brouillon', 'Brouillon'),
        ('valide', 'Validé'),
        ('archive', 'Archivé')
    ], string="État", default='brouillon')
    
    # Signatures
    signataire_ids = fields.Many2many(
        'hr.employee',
        'pv_commission_signataire_rel',
        'pv_id',
        'employee_id',
        string="Signataires"
    )
    
    date_validation = fields.Datetime(string="Date de validation", readonly=True)
    
    # Pièces jointes
    attachment_ids = fields.Many2many(
        'ir.attachment',
        string="Pièces jointes"
    )
    
    @api.model
    def create(self, vals):
        if vals.get('name', '/') == '/':
            vals['name'] = self.env['ir.sequence'].next_by_code('almiyah.pv.commission') or '/'
        return super(PVCommission, self).create(vals)
    
    def action_valider_pv(self):
        """Valider le PV et mettre à jour la réclamation"""
        for record in self:
            record.state = 'valide'
            record.date_validation = fields.Datetime.now()
            
            # Mettre à jour la réclamation liée
            if record.reclamation_id:
                decision_text = dict(record._fields['decision'].selection).get(record.decision, '')
                record.reclamation_id.write({
                    'decision_commission': f"{decision_text} - Montant: {record.montant_dedommagement} DA",
                    'etat_reclamation': 'commission'
                })
    
    def action_archiver_pv(self):
        """Archiver le PV"""
        self.state = 'archive'