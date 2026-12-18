
from django.contrib import admin

from .models import (
    Contact,
    City,
    Status,
    Customer,
    Service,
    Service_Man,
    Booking,
    BookUpdate,
)


# ==========================================
# Administration Branding
# ==========================================

admin.site.site_header = "GharSewa Administration"
admin.site.site_title = "GharSewa Admin"
admin.site.index_title = "Marketplace Management"


# ==========================================
# Contact Management
# ==========================================

@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = (
        'sno',
        'name',
        'email',
        'phone',
        'timeStamp',
    )

    search_fields = ('name', 'email', 'phone', 'content')
    list_filter = ('timeStamp',)
    ordering = ('-timeStamp',)
    readonly_fields = ('timeStamp',)
    list_per_page = 25


# ==========================================
# City Management
# ==========================================

@admin.register(City)
class CityAdmin(admin.ModelAdmin):
    list_display = ('id', 'city')
    search_fields = ('city',)
    ordering = ('city',)
    list_per_page = 25


# ==========================================
# Status Management
# ==========================================

@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ('id', 'status')
    search_fields = ('status',)
    ordering = ('id',)


# ==========================================
# Customer Management
# ==========================================

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'phone',
        'address',
        'date_joined',
    )

    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__email',
        'phone',
        'address',
    )

    list_filter = ('date_joined',)
    list_select_related = ('user',)
    readonly_fields = ('date_joined',)
    ordering = ('-date_joined',)
    list_per_page = 25


# ==========================================
# Service Management
# ==========================================

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = (
        'service_id',
        'service_name',
        'pub_date',
    )

    search_fields = ('service_name', 'service_desc')
    list_filter = ('pub_date',)
    readonly_fields = ('pub_date',)
    ordering = ('service_name',)
    list_per_page = 25


# ==========================================
# Service Provider Management
# ==========================================

@admin.register(Service_Man)
class ServiceManAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'service',
        'city',
        'phone',
        'experience',
        'status',
        'date_joined',
    )

    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'user__email',
        'service__service_name',
        'city__city',
        'phone',
        'address',
    )

    list_filter = (
        'status',
        'service',
        'city',
        'date_joined',
    )

    list_select_related = (
        'user',
        'service',
        'city',
        'status',
    )

    readonly_fields = ('date_joined',)
    ordering = ('-date_joined',)
    list_per_page = 25


# ==========================================
# Booking Management
# ==========================================

@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'customer',
        'user',
        'status',
        'book_date',
        'book_days',
        'book_hours',
    )

    search_fields = (
        'customer__user__username',
        'customer__user__first_name',
        'customer__user__last_name',
        'user__user__username',
        'user__user__first_name',
        'user__user__last_name',
    )

    list_filter = (
        'status',
        'book_date',
    )

    list_select_related = (
        'customer__user',
        'user__user',
        'status',
    )

    ordering = ('-book_date', '-id')
    list_per_page = 25


# ==========================================
# Booking Update Management
# ==========================================

@admin.register(BookUpdate)
class BookUpdateAdmin(admin.ModelAdmin):
    list_display = (
        'update_id',
        'book_id',
        'short_description',
        'timestamp',
    )

    search_fields = (
        '=book_id',
        'update_desc',
    )

    list_filter = ('timestamp',)
    readonly_fields = ('timestamp',)
    ordering = ('-timestamp', '-update_id')
    list_per_page = 25

    @admin.display(description='Description')
    def short_description(self, obj):
        if len(obj.update_desc) > 80:
            return obj.update_desc[:80] + '...'

        return obj.update_desc
