# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta

class Reclamation(models.Model):
    """Extension du modèle CRM Lead pour gérer les réclamations"""
    _inherit = 'crm.lead'
    
    # Marquer comme réclamation
    is_reclamation = fields.Boolean(string="Est une réclamation", default=False)
    
    # Identifiant unique de la réclamation
    numero_reclamation = fields.Char(
        string="N° Réclamation",
        readonly=True,
        copy=False
    )
    
    #MALAKK Ajouter ces champs dans la classe Reclamation
    agents_commerciaux_ids = fields.Many2many(
        'hr.employee',
        'reclamation_agent_commercial_rel',
        'reclamation_id',
        'employee_id',
        string="Agents commerciaux désignés",
        domain=[('department_id.name', 'ilike', 'commercial')]
    )  
    
    # Date de la réclamation
    date_reclamation = fields.Datetime(
        string="Date de réclamation",
        default=fields.Datetime.now,
        required=True
    )
    
    # Objet de la réclamation
    objet_reclamation = fields.Char(
        string="Objet de la réclamation"
    )
    
    # Type de réclamation
    type_reclamation = fields.Selection([
        ('technique', 'Technique'),
        ('commercial', 'Commercial')
    ], string="Type de réclamation", default='commercial')
    
    # Origine de la réclamation
    origine_reclamation = fields.Selection([
        ('citoyen', 'Citoyen'),
        ('entreprise', 'Entreprise'),
        ('cellule_veille', 'Cellule de Veille')
    ], string="Origine", compute='_compute_origine_reclamation', store=True)
    
    # Canal de saisie
    canal_saisie = fields.Selection([
        ('en_ligne', 'En ligne'),
        ('guichet', 'Au guichet')
    ], string="Canal de saisie", default='en_ligne')
    
    # Agent clientèle assigné
    agent_clientele_id = fields.Many2one(
        'res.users',
        string="Agent clientèle"
    )
    
    # Agence (via company)
    agence_id = fields.Many2one(
        'res.company',
        string="Agence",
        default=lambda self: self.env.company,
        required=True
    )
    
    # Documents justificatifs (utilise le système de pièces jointes Odoo)
    document_ids = fields.Many2many(
        'ir.attachment',
        string="Pièces justificatives"
    )
    
    # États spécifiques aux réclamations
    etat_reclamation = fields.Selection([
        ('nouvelle', 'Nouvelle'),
        ('en_cours', 'En cours de traitement'),
        ('commission', 'En commission'),
        ('validation_comptable', 'En validation comptable'),
        ('cloturee', 'Clôturée'),
        ('archivee', 'Archivée')
    ], string="État de la réclamation", default='nouvelle', tracking=True)
    
    # Informations sur le réclamant (computed depuis partner)
    type_reclamant = fields.Selection(
        related='partner_id.type_reclamant',
        string="Type de réclamant",
        readonly=True
    )
    
    commune_reclamant = fields.Char(
        related='partner_id.commune',
        string="Commune",
        readonly=True
    )
    
    # MALAAAK Ajouter ces champs
    decision_commission = fields.Text(string="Décision de la commission")
    notes_internes = fields.Html(string="Notes internes d'étude")
    date_etude = fields.Datetime(string="Date d'étude")
    
    # MALAAAK Validation comptable
    validation_comptable = fields.Boolean(string="Validé par comptable")
    comptable_id = fields.Many2one('res.users', string="Comptable validateur")
    date_validation_comptable = fields.Datetime(string="Date validation comptable")
    
    # MALAAAK Facture rectificative
    facture_rectificative_id = fields.Many2one('account.move', string="Facture rectificative")
    
    # MALAAAAK État et clôture
    state = fields.Selection([
        ('nouvelle', 'Nouvelle'),
        ('en_cours', 'En cours de traitement'),
        ('validee', 'Validée par comptable'),
        ('cloturee', 'Clôturée'),
    ], string="État", default='nouvelle')
    
    date_cloture = fields.Datetime(string="Date de clôture")
    active = fields.Boolean(default=True)
    
    @api.depends('partner_id.type_reclamant')
    def _compute_origine_reclamation(self):
        for record in self:
            if record.partner_id:
                record.origine_reclamation = record.partner_id.type_reclamant
            else:
                record.origine_reclamation = False
    
    # AJOUT: Synchroniser objet_reclamation avec name
    @api.onchange('objet_reclamation')
    def _onchange_objet_reclamation(self):
        """Copier objet_reclamation dans name pour éviter l'erreur de validation"""
        if self.is_reclamation and self.objet_reclamation:
            self.name = self.objet_reclamation
    
    @api.model_create_multi
    def create(self, vals_list):
        """Générer automatiquement un numéro de réclamation"""
        for vals in vals_list:
            if vals.get('is_reclamation'):
                # Générer le numéro de réclamation
                if not vals.get('numero_reclamation'):
                    vals['numero_reclamation'] = self.env['ir.sequence'].next_by_code('almiyah.reclamation') or '/'
                
                # Synchroniser objet_reclamation avec name
                if vals.get('objet_reclamation') and not vals.get('name'):
                    vals['name'] = vals['objet_reclamation']
                elif not vals.get('objet_reclamation') and vals.get('name'):
                    vals['objet_reclamation'] = vals['name']
        
        return super(Reclamation, self).create(vals_list)
    
    def write(self, vals):
        """Synchroniser objet_reclamation avec name lors de la mise à jour"""
        if self.is_reclamation:
            if 'objet_reclamation' in vals and not vals.get('name'):
                vals['name'] = vals['objet_reclamation']
            elif 'name' in vals and not vals.get('objet_reclamation'):
                vals['objet_reclamation'] = vals['name']
        
        return super(Reclamation, self).write(vals)
    
    def action_generer_accuse_reception(self):
        """Générer l'accusé de réception"""
        self.ensure_one()
        return self.env.ref('almiyah_reclamations.action_report_accuse_reception').report_action(self)
    
    def action_valider_comptable(self):
        """Valider le remboursement par le comptable"""
        self.validation_comptable = True
        self.comptable_id = self.env.user.id
        self.date_validation_comptable = fields.Datetime.now()
    
    def action_generer_facture_rectificative(self):
        """Générer une facture rectificative"""
        invoice_vals = {
            'move_type': 'out_refund',  # Facture d'avoir
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.today(),
            'ref': f"Rectification {self.numero_reclamation}",
        }
        invoice = self.env['account.move'].create(invoice_vals)
        self.facture_rectificative_id = invoice.id
    
    def action_cloturer(self):
        """Clôturer la réclamation"""
        self.state = 'cloturee'
        self.date_cloture = fields.Datetime.now()
    
    def action_archiver_reclamation(self):
        """Archiver la réclamation"""
        for record in self:
            if record.etat_reclamation == 'cloturee':
                record.etat_reclamation = 'archivee'
                record.active = False
            else:
                raise ValidationError(_("Seules les réclamations clôturées peuvent être archivées."))
    
    def action_cloturer_reclamation(self):
        """Clôturer la réclamation"""
        for record in self:
            record.etat_reclamation = 'cloturee'
    
    @api.model
    def _cron_archiver_reclamations(self):
        """Archiver automatiquement les réclamations clôturées depuis 30 jours"""
        date_limite = fields.Datetime.now() - timedelta(days=30)
        reclamations = self.search([
            ('state', '=', 'cloturee'),
            ('date_cloture', '<=', date_limite),
            ('active', '=', True)
        ])
        reclamations.write({'active': False})
    
    @api.onchange('type_reclamation')
    def _onchange_type_reclamation(self):
        """Adapter les champs selon le type"""
        if self.type_reclamation == 'commercial':
            self.type = 'opportunity'