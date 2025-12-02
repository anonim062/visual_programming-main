import logging
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Wallet, Donor, SybilScore, MatchingPool, Round, Proposal,
    Donation, Match, QFResult, Payout, ContractEvent, GovernanceToken, LogEntry
)

# -----------------------
# INLINE DEFINITIONS
# -----------------------
class DonorInline(admin.TabularInline):
    model = Donor
    extra = 0

class SybilScoreInline(admin.TabularInline):
    model = SybilScore
    extra = 0

class ProposalInline(admin.TabularInline):
    model = Proposal
    extra = 0

class DonationInline(admin.TabularInline):
    model = Donation
    extra = 0

class MatchInline(admin.TabularInline):
    model = Match
    extra = 0

class QFResultInline(admin.TabularInline):
    model = QFResult
    extra = 0

class PayoutInline(admin.TabularInline):
    model = Payout
    extra = 0

class ContractEventInline(admin.TabularInline):
    model = ContractEvent
    extra = 0


logger = logging.getLogger('admin')


# -----------------------
# MODEL ADMINS
# -----------------------


class LoggingModelAdmin(admin.ModelAdmin):
    """ModelAdmin that writes admin actions to the 'admin' logger."""
    def log_addition(self, request, object, message):
        super().log_addition(request, object, message)
        try:
            username = request.user.username if hasattr(request, 'user') and request.user.is_authenticated else 'Anonymous'
            logger.info(f"ADD: user={username} model={object.__class__.__name__} id={getattr(object, 'pk', None)} msg={message}")
        except Exception:
            pass

    def log_change(self, request, object, message):
        super().log_change(request, object, message)
        try:
            username = request.user.username if hasattr(request, 'user') and request.user.is_authenticated else 'Anonymous'
            logger.info(f"CHANGE: user={username} model={object.__class__.__name__} id={getattr(object, 'pk', None)} msg={message}")
        except Exception:
            pass

    def log_deletion(self, request, object, object_id):
        super().log_deletion(request, object, object_id)
        try:
            username = request.user.username if hasattr(request, 'user') and request.user.is_authenticated else 'Anonymous'
            logger.info(f"DELETE: user={username} model={object.__class__.__name__} id={object_id}")
        except Exception:
            pass
@admin.register(Wallet)
class WalletAdmin(LoggingModelAdmin):
    list_display = ("address", "status", "balance", "last_activity")
    search_fields = ("address",)
    list_filter = ("status",)
    inlines = [DonorInline, SybilScoreInline]


@admin.register(Donor)
class DonorAdmin(LoggingModelAdmin):
    list_display = ("username", "wallet", "reputation_score", "joined_at")
    search_fields = ("username", "wallet__address")
    list_filter = ("joined_at",)


@admin.register(SybilScore)
class SybilScoreAdmin(LoggingModelAdmin):
    list_display = ("wallet", "score", "verified_by", "last_updated")
    search_fields = ("verified_by", "wallet__address")
    list_filter = ("verified_by",)


@admin.register(MatchingPool)
class MatchingPoolAdmin(LoggingModelAdmin):
    list_display = ("pool_id", "total_funds", "allocated_funds", "replenished_by")
    search_fields = ("pool_id", "replenished_by")


@admin.register(Round)
class RoundAdmin(LoggingModelAdmin):
    list_display = ("round_id", "status", "start_date", "end_date", "matching_pool")
    search_fields = ("round_id",)
    list_filter = ("status", "start_date", "end_date")
    inlines = [ProposalInline, MatchInline, QFResultInline, PayoutInline, ContractEventInline]


@admin.register(Proposal)
class ProposalAdmin(LoggingModelAdmin):
    list_display = ("title", "proposer", "round", "status", "total_donations", "created_at")
    search_fields = ("title", "proposer__username")
    list_filter = ("status", "round")
    inlines = [DonationInline]


@admin.register(Donation)
class DonationAdmin(LoggingModelAdmin):
    list_display = ("donor", "proposal", "amount", "sybil_score", "tx_hash", "created_at")
    search_fields = ("tx_hash", "donor__username", "proposal__title")
    list_filter = ("created_at",)


@admin.register(Match)
class MatchAdmin(LoggingModelAdmin):
    list_display = ("proposal", "round", "matched_amount")
    search_fields = ("proposal__title",)


@admin.register(QFResult)
class QFResultAdmin(LoggingModelAdmin):
    list_display = ("proposal", "round", "calculated_match", "verified")
    list_filter = ("verified",)


@admin.register(Payout)
class PayoutAdmin(LoggingModelAdmin):
    list_display = ("proposal", "round", "amount", "tx_hash", "distributed_at")
    search_fields = ("tx_hash",)
    list_filter = ("distributed_at",)


@admin.register(ContractEvent)
class ContractEventAdmin(LoggingModelAdmin):
    list_display = ("event_type", "round", "proposal", "timestamp", "tx_hash")
    search_fields = ("event_type", "tx_hash")
    list_filter = ("event_type", "timestamp")


@admin.register(GovernanceToken)
class GovernanceTokenAdmin(LoggingModelAdmin):
    list_display = ("wallet", "role", "voting_power")
    search_fields = ("wallet__address",)
    list_filter = ("role",)


# ============================================================
# Log Viewer Admin
# ============================================================

@admin.register(LogEntry)
class LogViewerAdmin(admin.ModelAdmin):
    """Custom admin interface to view and manage log files"""
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    list_display = ('log_type_display', 'file_size_display', 'line_count_display', 'view_logs_button')
    list_per_page = 100
    change_list_template = 'admin/log_viewer.html'
    
    def log_type_display(self, obj):
        return obj.get_log_type_display()
    log_type_display.short_description = "Log File"
    
    def file_size_display(self, obj):
        stats = LogEntry.get_log_stats(obj.log_type)
        return f"{stats['size_kb']} KB"
    file_size_display.short_description = "File Size"
    
    def line_count_display(self, obj):
        stats = LogEntry.get_log_stats(obj.log_type)
        return stats['lines']
    line_count_display.short_description = "Lines"
    
    def view_logs_button(self, obj):
        return format_html(
            '<a class="button" href="?view={}" style="background-color: #417690; color: white; padding: 5px 10px; text-decoration: none; border-radius: 3px;">View</a>',
            obj.log_type
        )
    view_logs_button.short_description = "Action"
    
    def changelist_view(self, request, extra_context=None):
        """Override to display log content"""
        from django.conf import settings
        
        # Create pseudo LogEntry objects for each log file
        log_types = ['django', 'errors', 'admin']
        log_entries = []
        
        for log_type in log_types:
            entry = LogEntry(log_type=log_type)
            stats = LogEntry.get_log_stats(log_type)
            entry.file_size_kb = stats['size_kb']
            entry.line_count = stats['lines']
            log_entries.append(entry)
        
        # Check if viewing a specific log
        view_log = request.GET.get('view')
        log_content = None
        selected_log = None
        
        if view_log in ['django', 'errors', 'admin']:
            selected_log = view_log
            log_content = LogEntry.read_log_content(view_log, lines=100)
        
        extra_context = extra_context or {}
        extra_context['log_entries'] = log_entries
        extra_context['log_content'] = log_content
        extra_context['selected_log'] = selected_log
        extra_context['log_display'] = True
        
        # Bypass normal queryset to avoid DB queries
        self.queryset_override = log_entries
        
        return super().changelist_view(request, extra_context)
    
    def get_queryset(self, request):
        """Override to return pseudo objects"""
        if hasattr(self, 'queryset_override'):
            return self.queryset_override
        return super().get_queryset(request)
