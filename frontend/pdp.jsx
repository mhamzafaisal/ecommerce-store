import { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowRight, ArrowUpRight, Box, Check, ChevronDown, ChevronRight,
  CircleAlert, Heart, Minus, Plus, Share2, ShoppingBag, Star, Truck, X,
} from 'lucide-react';
import '@fontsource-variable/inter';
import './pdp.css';

const product = {
  name: 'Calder 3-Seat Sofa',
  material: 'Full-grain leather',
  price: 1199,
  oldPrice: 1499,
  sale: 'Black Friday · 20% off',
  colors: [
    { id: 'cognac', name: 'Cognac', hex: '#b67445', image: 'calder-3-seat-sofa.webp' },
    { id: 'brown', name: 'Brown', hex: '#624133', image: 'calder-3-seat-sofa-brown.webp' },
    { id: 'black', name: 'Black', hex: '#2d2d2c', image: 'calder-3-seat-sofa-black.webp' },
    { id: 'beige', name: 'Beige', hex: '#dbc9aa', image: 'calder-3-seat-sofa-beige.webp' },
    { id: 'navy', name: 'Navy', hex: '#303e54', image: 'calder-3-seat-sofa-navy.webp' },
  ],
  images: [
    { name: 'Room view', className: 'view-room' },
    { name: 'Sofa close-up', className: 'view-sofa' },
    { name: 'Arm and stitching', className: 'view-arm' },
    { name: 'Seat and cushions', className: 'view-seat' },
  ],
  dimensions: [
    { label: 'Width', inches: 84 },
    { label: 'Depth', inches: 36 },
    { label: 'Height', inches: 33 },
    { label: 'Seat height', inches: 18 },
  ],
  rating: { average: 4.8, total: 1204, breakdown: [88, 8, 2, 1, 1] },
  reviews: [
    { name: 'Maya R.', stars: 5, date: '2026-11-25', title: 'Even better in person', body: 'The cognac is rich and warm, especially in the afternoon light. The cushions are supportive and there’s plenty of room for the whole family.' },
    { name: 'Jordan L.', stars: 5, date: '2026-11-18', title: 'Worth the wait', body: 'The leather has a lovely texture and the sofa looks right at home in our living room. Delivery was smooth and the legs were easy to attach.' },
    { name: 'Alex M.', stars: 4, date: '2026-11-09', title: 'Beautiful and well made', body: 'It feels sturdy and looks great. The seat is a little firmer than I expected, but it’s already softening up after a few weeks of use.' },
  ],
  delivery: 'Arrives Dec 3 to 6',
  sections: [
    { id: 'details', title: 'Details and Care', body: 'The Calder pairs full-grain leather with a solid wood frame and supportive foam cushions. Dust with a soft, dry cloth and blot spills promptly. Keep the leather out of prolonged direct sunlight.' },
    { id: 'shipping', title: 'Shipping and Returns', body: 'Delivery is free. If the Calder isn’t right for your space, start a free return within 30 days of delivery. Keep the original packaging for your return.' },
    { id: 'warranty', title: 'Warranty', body: 'A one-year limited warranty covers manufacturing defects in the frame, upholstery, and construction. Keep your order confirmation for any warranty claim.' },
  ],
  related: [
    { slug: 'rowan-lounge-chair', alt: 'Wood-framed lounge chair with a light cushion' },
    { slug: 'arden-coffee-table', alt: 'Warm walnut coffee table with a rounded top' },
    { slug: 'ellis-side-table', alt: 'Sculptural wood side table in a sunlit living room' },
    { slug: 'haven-ottoman', alt: 'Round upholstered ottoman in a neutral woven fabric' },
  ],
};

const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 2, minimumFractionDigits: 0 });
const numbers = new Intl.NumberFormat('en-US');
const reviewDate = new Intl.DateTimeFormat('en-US', { dateStyle: 'medium', timeZone: 'UTC' });

function Breadcrumb({ links }) {
  return (
    <nav aria-label="Breadcrumb" className="pdp-shell breadcrumbs">
      <ol>
        <li><a href={links.home}>Home</a></li>
        <li><ChevronRight size={13} aria-hidden="true" /><a href={links.livingRoom}>Living Room</a></li>
        <li><ChevronRight size={13} aria-hidden="true" /><a href={links.sofas}>Sofas</a></li>
        <li aria-current="page"><ChevronRight size={13} aria-hidden="true" /><span>{product.name}</span></li>
      </ol>
    </nav>
  );
}

function Gallery({ imageBase, color, active, onSelect, saved, busy, onWishlist, onShare }) {
  const touch = useRef(null);
  const photo = product.images[active];
  const image = `${imageBase}${color.image}`;

  function completeSwipe(event) {
    if (!touch.current) return;
    const { clientX, clientY } = event.changedTouches[0];
    const horizontal = clientX - touch.current.clientX;
    const vertical = clientY - touch.current.clientY;
    touch.current = null;
    if (Math.abs(horizontal) > 40 && Math.abs(horizontal) > Math.abs(vertical)) {
      onSelect((active + (horizontal < 0 ? 1 : -1) + product.images.length) % product.images.length);
    }
  }

  return (
    <section className="gallery" aria-label="Product gallery">
      <div className={`gallery-stage ${photo.className}`}
        onTouchStart={(event) => { touch.current = event.touches[0]; }}
        onTouchEnd={completeSwipe}
        onTouchCancel={() => { touch.current = null; }}>
        <div className="gallery-zoom">
          <img src={image} alt={`${photo.name} of the ${product.name} in ${color.name}`} fetchPriority="high" draggable="false" />
        </div>
        <button type="button" className="gallery-action gallery-share" onClick={onShare} aria-label="Share product">
          <Share2 size={18} aria-hidden="true" />
        </button>
        <button type="button" className="gallery-action gallery-heart" onClick={onWishlist} disabled={busy} aria-label="Save to wishlist" aria-pressed={saved}>
          <Heart size={20} className={saved ? 'fill-sale text-sale' : undefined} aria-hidden="true" />
        </button>
        <span className="gallery-count" role="status">
          <span aria-hidden="true">{active + 1} / {product.images.length}</span>
          <span className="sr-only">Image {active + 1} of {product.images.length}</span>
        </span>
      </div>
      <div className="sm:hidden gallery-progress" aria-hidden="true">
        <span style={{ width: `${100 / product.images.length}%`, transform: `translateX(${active * 100}%)` }} />
      </div>
      <div className="gallery-thumbs" aria-label="Gallery views">
        {product.images.map(({ name, className }, index) => (
          <button key={name} type="button" className={`gallery-thumb ${className}`} aria-label={`Show ${name.toLowerCase()}`} aria-pressed={active === index} onClick={() => onSelect(index)}>
            <img src={image} alt="" draggable="false" />
          </button>
        ))}
      </div>
    </section>
  );
}

function Stars({ value }) {
  return (
    <span className="inline-flex items-center gap-0.5 text-amber" aria-label={`${value} out of 5 stars`} role="img">
      {Array.from({ length: 5 }, (_, index) => <Star key={index} size={16} className={index < Math.round(value) ? 'fill-current' : undefined} aria-hidden="true" />)}
    </span>
  );
}

function ColorSelector({ color, onSelect, variants }) {
  return (
    <fieldset className="color-selector">
      <legend className="text-sm font-semibold">Color: <span className="font-normal text-muted">{color.name}</span></legend>
      <div className="mt-2.5 flex flex-wrap gap-2.5">
        {product.colors.filter(({ id }) => variants[id]).map((option) => (
          <label key={option.id} className="swatch" title={option.name}>
            <input type="radio" name="color" value={option.id} checked={color.id === option.id} onChange={() => onSelect(option)} />
            <span className="swatch-dot" style={{ '--swatch': option.hex }} aria-hidden="true" />
            <span className="sr-only">{option.name}</span>
          </label>
        ))}
      </div>
    </fieldset>
  );
}

function Dimensions({ onRoom }) {
  return (
    <section className="mt-5" aria-labelledby="dimensions-title">
      <div className="mb-2.5 flex flex-wrap items-center justify-between gap-1.5">
        <h2 className="text-sm font-semibold" id="dimensions-title">Dimensions</h2>
        <button type="button" className="room-link" onClick={onRoom}><Box size={16} aria-hidden="true" /> View in Your Room</button>
      </div>
      <dl className="dimension-grid">
        {product.dimensions.map(({ label, inches }) => (
          <div key={label} className="dimension">
            <dt className="text-xs leading-4 text-muted">{label}</dt>
            <dd className="text-sm font-semibold sm:text-base">{inches} <span className="text-xs font-medium">in</span></dd>
          </div>
        ))}
      </dl>
    </section>
  );
}

function Accordion({ section, open, onToggle }) {
  return (
    <section className="accordion" id={section.id}>
      <h2>
        <button type="button" aria-expanded={open} aria-controls={`${section.id}-content`} onClick={onToggle}>
          {section.title}
          <ChevronDown size={17} className={open ? 'rotate-180' : undefined} aria-hidden="true" />
        </button>
      </h2>
      <div id={`${section.id}-content`} className={`accordion-content ${open ? 'is-open' : ''}`} aria-hidden={!open}>
        <div><p>{section.body}</p></div>
      </div>
    </section>
  );
}

function PurchaseButtons({ disabled, onAdd, onBuy }) {
  return (
    <>
      <button type="button" className="purchase-button purchase-secondary" disabled={disabled} onClick={onBuy}>Buy Now</button>
      <button type="button" className="purchase-button purchase-primary" disabled={disabled} onClick={onAdd}>
        <ShoppingBag size={17} aria-hidden="true" /> Add to Cart
      </button>
    </>
  );
}

function ProductInfo({ color, setColor, variants, quantity, setQuantity, maxQuantity, purchase, onRoom, expanded, setExpanded }) {
  const { average, total } = product.rating;
  const price = variants[color.id]?.price ?? product.price;

  return (
    <article className="product-info" aria-labelledby="product-title">
      <h1 className="text-[28px] leading-[1.15] font-bold tracking-[-0.045em] lg:text-[32px]" id="product-title">{product.name}</h1>
      <p className="mt-1.5 text-sm text-muted sm:text-[15px]">{product.material}, {color.name}</p>
      <div className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-2" aria-label="Price">
        <span className="text-[30px] leading-9 font-bold tracking-[-0.045em] text-forest sm:text-[32px]">{usd.format(price)}</span>
        {price < product.oldPrice && <>
          <s className="text-sm font-medium text-muted sm:text-base">{usd.format(product.oldPrice)}</s>
          <span className="sale-badge">{product.sale}</span>
        </>}
      </div>
      <a href="#reviews" className="rating-link mt-3 inline-flex flex-wrap items-center gap-x-2.5 gap-y-1">
        <Stars value={average} />
        <span>{average} ({numbers.format(total)} reviews)</span>
      </a>

      <div className="mt-4 border-t border-line pt-4">
        <ColorSelector color={color} onSelect={setColor} variants={variants} />
        <Dimensions onRoom={onRoom} />
        <div className="mt-4 flex items-center gap-3.5">
          <span className="text-sm font-semibold" id="quantity-label">Quantity</span>
          <div className="quantity" role="group" aria-labelledby="quantity-label">
            <button type="button" aria-label="Decrease quantity" disabled={quantity <= 1} onClick={() => setQuantity(quantity - 1)}><Minus size={16} aria-hidden="true" /></button>
            <output aria-label="Selected quantity">{quantity}</output>
            <button type="button" aria-label="Increase quantity" disabled={quantity >= maxQuantity} onClick={() => setQuantity(quantity + 1)}><Plus size={16} aria-hidden="true" /></button>
          </div>
          {maxQuantity === 0 && <span className="text-sm font-medium text-plum">Sold out</span>}
        </div>
        <div className="mt-4 hidden grid-cols-2 gap-3 sm:grid"><PurchaseButtons {...purchase} /></div>
        <div className="delivery">
          <Truck size={21} aria-hidden="true" />
          <div>
            <p className="text-sm font-semibold text-ink">{product.delivery}</p>
            <p className="mt-0.5 text-xs text-muted sm:text-[13px]">Free delivery · Free 30-day returns</p>
          </div>
        </div>
      </div>

      <div className="mt-4 border-b border-line">
        {product.sections.map((section) => (
          <Accordion key={section.id} section={section} open={expanded === section.id} onToggle={() => setExpanded(expanded === section.id ? '' : section.id)} />
        ))}
      </div>
    </article>
  );
}

function Reviews() {
  const { average, total, breakdown } = product.rating;
  return (
    <section className="reviews-section" id="reviews" aria-labelledby="reviews-title">
      <div className="pdp-shell">
        <h2 className="section-title" id="reviews-title">Customer Reviews</h2>
        <div className="reviews-grid">
          <div className="review-summary">
            <div className="mb-5 flex flex-wrap items-center gap-x-4 gap-y-2">
              <span className="text-[40px] leading-none font-bold tracking-[-0.06em]">{average}<span className="ml-1 text-lg font-medium text-muted">/ 5</span></span>
              <div className="flex flex-col gap-1.5">
                <Stars value={average} />
                <span className="text-xs text-muted">{numbers.format(total)} reviews</span>
              </div>
            </div>
            <ol className="space-y-2.5" aria-label="Rating breakdown">
              {breakdown.map((percent, index) => (
                <li key={index} className="rating-row">
                  <span>{5 - index} <Star size={13} className="text-amber" aria-hidden="true" /><span className="sr-only"> stars</span></span>
                  <div className="rating-track" aria-hidden="true"><div style={{ width: `${percent}%` }} /></div>
                  <span>{percent}%</span>
                </li>
              ))}
            </ol>
          </div>
          <div className="review-list">
            {product.reviews.map((review) => (
              <article key={review.name} className="review">
                <header className="flex flex-wrap items-start justify-between gap-x-4 gap-y-2">
                  <div className="flex items-center gap-3">
                    <span className="review-avatar" aria-hidden="true">{review.name.replaceAll('.', '').split(' ').map((name) => name[0]).join('')}</span>
                    <p className="text-sm font-semibold">{review.name}</p>
                  </div>
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-muted">
                    <Stars value={review.stars} />
                    <time dateTime={review.date}>{reviewDate.format(new Date(review.date))}</time>
                  </div>
                </header>
                <h3 className="mt-3.5 text-base font-semibold">{review.title}</h3>
                <p className="mt-1 text-sm leading-relaxed text-muted">{review.body}</p>
              </article>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

function RelatedProducts({ items, imageBase, busy, onAdd, livingRoom }) {
  return (
    <section className="pdp-shell related-section" aria-labelledby="related-title">
      <div className="mb-5 flex flex-wrap items-baseline justify-between gap-2 sm:mb-6">
        <h2 className="section-title" id="related-title">You May Also Like</h2>
        <a className="room-link" href={livingRoom}>Shop living room <ArrowUpRight size={16} aria-hidden="true" /></a>
      </div>
      <div className="grid grid-cols-2 gap-x-3 gap-y-6 sm:gap-x-5 lg:grid-cols-4">
        {product.related.filter(({ slug }) => items[slug]).map(({ slug, alt }) => {
          const item = items[slug];
          return (
            <article className="related-card" key={slug}>
              <a className="related-link" href={item.href}>
                <div className="related-image"><img src={`${imageBase}${slug}.webp`} alt={alt} loading="lazy" /></div>
                <h3 className="related-card-title">{item.name}</h3>
              </a>
              <div className="related-card-content">
                <div className="related-card-bottom">
                  <p className="text-sm font-semibold text-forest">{usd.format(item.price)}</p>
                  <button type="button" className="quick-add" disabled={busy || !item.stock} onClick={() => onAdd(item, 1)} aria-label={`Quick add ${item.name}`}>
                    {item.stock ? <><Plus size={15} aria-hidden="true" /> Quick add</> : 'Sold out'}
                  </button>
                </div>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}

function RoomDialog({ dialog, color }) {
  const [width, setWidth] = useState('144');
  const [depth, setDepth] = useState('120');
  const [sofaWidth, sofaDepth] = product.dimensions.map(({ inches }) => inches);
  const roomWidth = Number(width);
  const roomDepth = Number(depth);
  const validRoom = roomWidth > 0 && roomDepth > 0;
  const fits = roomWidth >= sofaWidth && roomDepth >= sofaDepth;
  return (
    <dialog ref={dialog} className="pdp-dialog" aria-labelledby="room-title">
      <form method="dialog"><button type="submit" className="dialog-close" aria-label="Close room preview"><X size={20} aria-hidden="true" /></button></form>
      <h2 className="text-xl font-semibold" id="room-title">View in Your Room</h2>
      <p className="mt-2 text-sm text-muted">Enter the available floor space to preview the sofa’s footprint.</p>
      <div className="mt-4 grid grid-cols-2 gap-3">
        <label className="room-input">Width (in)<input type="number" min="1" value={width} onChange={(event) => setWidth(event.target.value)} /></label>
        <label className="room-input">Depth (in)<input type="number" min="1" value={depth} onChange={(event) => setDepth(event.target.value)} /></label>
      </div>
      <div className="room-visual" aria-hidden="true">
        {validRoom && <div className="room-outline" style={{ '--room-ratio': roomWidth / roomDepth }}>
          {fits && <span style={{ width: `${sofaWidth / roomWidth * 100}%`, height: `${sofaDepth / roomDepth * 100}%`, background: color.hex }} />}
        </div>}
      </div>
      <p className="mt-3 text-sm font-medium text-forest" role="status">
        {validRoom ? `The ${sofaWidth} × ${sofaDepth} in sofa ${fits ? 'fits in this footprint.' : 'needs more floor space.'}` : 'Enter the width and depth of your room.'}
      </p>
    </dialog>
  );
}

function ProductPage({ config }) {
  const { links, imageBase, variants } = config;
  const [color, setColor] = useState(() => product.colors.find(({ id }) => id === config.initialColor));
  const [active, setActive] = useState(0);
  const [quantity, setQuantity] = useState(1);
  const [saved, setSaved] = useState(config.saved);
  const [busy, setBusy] = useState(false);
  const [toast, setToast] = useState(null);
  const [expanded, setExpanded] = useState(() => window.location.hash.slice(1));
  const [shareUrl, setShareUrl] = useState('');
  const roomDialog = useRef(null);
  const shareDialog = useRef(null);
  const sessionRequest = useRef(false);
  const selected = variants[color.id];
  const maxQuantity = Math.min(10, selected.stock);

  useEffect(() => {
    if (!toast) return;
    const timer = window.setTimeout(() => setToast(null), 3400);
    return () => window.clearTimeout(timer);
  }, [toast]);

  useEffect(() => {
    const help = document.querySelector('[data-product-help]');

    function openHelp(event) {
      const link = event.target.closest('a');
      if (link) setExpanded(link.hash.slice(1));
    }

    function readHash() {
      const id = window.location.hash.slice(1);
      if (product.sections.some((section) => section.id === id)) setExpanded(id);
    }

    help.hidden = false;
    help.addEventListener('click', openHelp);
    window.addEventListener('hashchange', readHash);
    document.getElementById(window.location.hash.slice(1))?.scrollIntoView({ behavior: 'instant' });
    return () => {
      help.removeEventListener('click', openHelp);
      window.removeEventListener('hashchange', readHash);
    };
  }, []);

  async function post(url, body) {
    const response = await fetch(url, {
      method: 'POST',
      headers: { Accept: 'application/json', 'X-CSRFToken': config.csrfToken },
      body,
    });
    return { ok: response.ok, data: await response.json() };
  }

  async function updateSession(url, data, onResult, errorMessage) {
    if (sessionRequest.current) return;
    sessionRequest.current = true;
    setBusy(true);
    try {
      onResult(await post(url, new URLSearchParams(data)));
    } catch {
      setToast({ message: errorMessage, error: true });
    } finally {
      sessionRequest.current = false;
      setBusy(false);
    }
  }

  function addToCart(item, units, buyNow = false) {
    return updateSession(item.addUrl, { quantity: units }, ({ ok, data }) => {
      if (Number.isInteger(data.cartCount)) {
        const cart = document.querySelector('[data-header-cart]');
        cart.querySelector('.cart-count').textContent = data.cartCount;
        cart.setAttribute('aria-label', `Cart, ${data.cartCount} ${data.cartCount === 1 ? 'item' : 'items'}`);
      }
      if (ok && buyNow) window.location.assign(links.checkout);
      else setToast({ message: ok ? 'Added to cart' : data.message, error: !ok });
    }, 'Couldn’t update your cart. Please try again.');
  }

  function toggleWishlist() {
    return updateSession(config.wishlistUpdateUrl, { saved: saved ? '0' : '1' }, ({ ok, data }) => {
      if (ok) setSaved(data.saved);
      else setToast({ message: 'Couldn’t update your wishlist.', error: true });
    }, 'Couldn’t update your wishlist. Please try again.');
  }

  function selectColor(option) {
    setColor(option);
    setActive(0);
    setQuantity((previous) => Math.min(previous, Math.max(1, variants[option.id].stock)));
  }

  async function share() {
    const url = new URL(selected.href, window.location.origin).href;
    try {
      if (navigator.share) await navigator.share({ title: product.name, url });
      else {
        await navigator.clipboard.writeText(url);
        setToast({ message: 'Link copied' });
      }
    } catch (error) {
      if (error.name === 'AbortError') return;
      setShareUrl(url);
      shareDialog.current.showModal();
    }
  }

  const purchase = { disabled: busy || !maxQuantity, onAdd: () => addToCart(selected, quantity), onBuy: () => addToCart(selected, quantity, true) };

  return (
    <>
      <Breadcrumb links={links} />
      <div className="pdp-shell product-grid">
        <Gallery imageBase={imageBase} color={color} active={active} onSelect={setActive} saved={saved} busy={busy} onWishlist={toggleWishlist} onShare={share} />
        <div className="product-info-column">
          <ProductInfo color={color} setColor={selectColor} variants={variants} quantity={quantity} setQuantity={setQuantity} maxQuantity={maxQuantity}
            purchase={purchase} onRoom={() => roomDialog.current.showModal()} expanded={expanded} setExpanded={setExpanded} />
        </div>
      </div>
      <Reviews />
      <RelatedProducts items={config.related} imageBase={imageBase} busy={busy} onAdd={addToCart} livingRoom={links.livingRoom} />
      <div className="purchase-dock sm:hidden" aria-label="Purchase options"><PurchaseButtons {...purchase} /></div>
      <div className="toast-region" role="status" aria-atomic="true">
        {toast && <div className={`toast ${toast.error ? 'toast-error' : ''}`}>
          {toast.error ? <CircleAlert size={19} aria-hidden="true" /> : <Check size={19} aria-hidden="true" />}
          {toast.message}
        </div>}
      </div>
      <RoomDialog dialog={roomDialog} color={color} />
      <dialog ref={shareDialog} className="pdp-dialog" aria-labelledby="share-title">
        <form method="dialog"><button type="submit" className="dialog-close" aria-label="Close sharing options"><X size={20} aria-hidden="true" /></button></form>
        <h2 className="text-xl font-semibold" id="share-title">Share the Calder Sofa</h2>
        <label className="room-input mt-4">Product link<input readOnly value={shareUrl} onFocus={(event) => event.target.select()} /></label>
      </dialog>
    </>
  );
}

const config = JSON.parse(document.getElementById('product-page-data').textContent);
createRoot(document.getElementById('product-page')).render(<ProductPage config={config} />);
