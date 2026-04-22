# -*- coding: utf-8 -*-
from odoo import models, fields, api

class Reclamant(models.Model):
    """Extension du modèle res.partner pour gérer les réclamants"""
    _inherit = 'res.partner'
    
    # Champ pour distinguer citoyen/entreprise
    type_reclamant = fields.Selection([
        ('citoyen', 'Citoyen'),
        ('entreprise', 'Entreprise'),
        ('cellule_veille', 'Cellule de Veille')
    ], string="Type de réclamant", default='citoyen')
    
    # Commune du réclamant
    commune = fields.Char(string="Commune")
    
    # Raison sociale (pour les entreprises)
    raison_sociale = fields.Char(string="Raison Sociale")
    
    # Relation avec les réclamations
    reclamation_ids = fields.One2many(
        'crm.lead', 
        'partner_id', 
        string="Réclamations",
        domain=[('is_reclamation', '=', True)]
    )
    
    # Compteur de réclamations
    reclamation_count = fields.Integer(
        string="Nombre de réclamations",
        compute='_compute_reclamation_count'
    )
    
    @api.depends('reclamation_ids')
    def _compute_reclamation_count(self):
        for record in self:
            record.reclamation_count = len(record.reclamation_ids)
    
    @api.onchange('type_reclamant')
    def _onchange_type_reclamant(self):
        """Adapter les champs selon le type de réclamant"""
        if self.type_reclamant == 'entreprise':
            self.company_type = 'company'
        else:
            self.company_type = 'person'