from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .cart import Cart
from .forms import CheckoutForm, RegisterForm
from .models import Category, Order, OrderItem, Product


def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.all().order_by('-created_at')

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    return render(request, 'store/product_list.html', {
        'category': category,
        'categories': categories,
        'products': products,
    })


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    return render(request, 'store/product_detail.html', {'product': product})


@require_POST
def cart_add(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    try:
        quantity = int(request.POST.get('quantity', 1))
    except ValueError:
        quantity = 1
    override = request.POST.get('override') == 'true'
    cart.add(product, quantity=quantity, override=override)
    return redirect('store:cart_detail')


@require_POST
def cart_remove(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.remove(product)
    return redirect('store:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    # Cart length counts units, while each row represents a product.
    cart_items = list(iter(cart))
    return render(request, 'store/cart_detail.html', {'cart': cart, 'cart_items': cart_items})


def register(request):
    if request.user.is_authenticated:
        return redirect('store:product_list')

    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome!')
            return redirect('store:product_list')
    else:
        form = RegisterForm()
    return render(request, 'store/register.html', {'form': form})


@login_required
def checkout(request):
    cart = Cart(request)
    original_quantity = len(cart)
    cart_items = list(iter(cart))
    if not cart_items:
        messages.error(request, 'Your cart is empty.')
        return redirect('store:product_list')

    if request.method == 'POST':
        if len(cart) < original_quantity:
            messages.error(request, 'A product in your cart is no longer available. Please review your cart.')
            return redirect('store:cart_detail')

        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    order = form.save(commit=False)
                    order.user = request.user
                    order.save()
                    for item in sorted(cart_items, key=lambda item: item['product'].pk):
                        cart_product = item['product']
                        product = Product.objects.select_for_update().filter(pk=cart_product.pk).first()
                        if product is None:
                            raise ValueError(f'{cart_product.name} is no longer available.')
                        if product.stock < item['quantity']:
                            raise ValueError(f'Not enough stock for {product.name}.')
                        OrderItem.objects.create(
                            order=order,
                            product=product,
                            price=product.price,
                            quantity=item['quantity'],
                        )
                        product.stock -= item['quantity']
                        product.save(update_fields=['stock'])
            except ValueError as error:
                messages.error(request, str(error))
                return redirect('store:cart_detail')

            cart.clear()
            return redirect('store:order_success', order_id=order.id)
    else:
        form = CheckoutForm(initial={'full_name': request.user.get_full_name()})

    for item in cart_items:
        item['price'] = item['product'].price
        item['total_price'] = item['price'] * item['quantity']

    return render(request, 'store/checkout.html', {
        'cart': cart,
        'cart_items': cart_items,
        'form': form,
        'total': sum(item['total_price'] for item in cart_items),
    })


@login_required
def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_success.html', {'order': order})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})
