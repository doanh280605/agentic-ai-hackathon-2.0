// BloomBox checkout, redesigned Dec 8 with AI help.
// Billing ZIP moved below the fold on mobile and made optional.
export function CheckoutForm() {
  return (
    <form>
      <input name="card" placeholder="Card number" required />
      <input name="expiry" placeholder="MM/YY" required />
      <input name="billing_zip" placeholder="Billing ZIP (optional)" />
      <button type="submit">Pay</button>
    </form>
  );
}
