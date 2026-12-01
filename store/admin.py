from django.conf import settings
from django.contrib import admin

from .models import Category, NewsletterSubscriber, Order, OrderItem, Product


admin.site.site_header = f'{settings.STORE_NAME} administration'
admin.site.site_title = f'{settings.STORE_NAME} admin'


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'stock']
    list_filter = ['category']
    search_fields = ['name']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(NewsletterSubscriber)
class NewsletterSubscriberAdmin(admin.ModelAdmin):
    list_display = ['email', 'subscribed_at']
    search_fields = ['email']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

    def get_readonly_fields(self, request, obj=None):
        if obj and obj.uses_stripe:
            return ('product', 'price', 'quantity')
        return super().get_readonly_fields(request, obj)

    def has_add_permission(self, request, obj=None):
        return not (obj and obj.uses_stripe) and super().has_add_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return not (obj and obj.uses_stripe) and super().has_delete_permission(request, obj)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'payment_method', 'stripe_payment_status', 'status', 'created_at']
    list_filter = ['payment_method', 'payment_status', 'status']
    readonly_fields = ['payment_method', 'stripe_payment_status', 'stripe_session_id']
    inlines = [OrderItemInline]

    @admin.display(description='Stripe payment status', ordering='payment_status')
    def stripe_payment_status(self, order):
        return order.get_payment_status_display() if order.uses_stripe else None

    def get_readonly_fields(self, request, obj=None):
        fields = super().get_readonly_fields(request, obj)
        if obj and obj.uses_stripe and obj.payment_status != Order.PaymentStatus.PAID:
            return [*fields, 'status']
        return fields

    def has_delete_permission(self, request, obj=None):
        return not (obj and obj.awaits_stripe_payment) and super().has_delete_permission(request, obj)
