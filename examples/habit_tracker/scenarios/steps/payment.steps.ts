// Givens and Whens of paying for the full version (spec.md, "Build step 4", point 2), in
// features/07-sign-in-payment-free-limit.feature. The Thens are in thens/payment.ts.
import { Given, When, needsTestSwitches } from './fixtures';
import type { Price } from './parameters';
import { SettingsScreen } from './screens';
import { expectPaymentPage } from './thens/payment';

Given("the payment provider accepts the user's payment", async ({ product }) => {
  needsTestSwitches(product, 'the payment provider is the stand-in for Stripe');
  await product.acceptPayments();
});

When('the user pays for the full version at the {price} on the payment page', async ({ tracker }, price: Price) => {
  // From Settings, since 'the offer leads to the payment page' goes there from the offer.
  const settings = await SettingsScreen.openFrom((await tracker.mainScreen()).page);
  const paymentPage = await settings.openPaymentPage(price.period);
  // A payment at the other price would give the user the full version too, so no Then step would see it.
  await expectPaymentPage(paymentPage.page, price.text);
  await paymentPage.pay();
});
