Feature: Shopping checkout
  As a customer
  I want server-priced checkout with stock checks
  So that totals cannot be tampered with from the browser

  Scenario: Checkout decrements stock and recomputes total
    Given products priced in cents with known stock
    When I place an order for 2 units of a 1299-cent product
    Then the order total is 2598 cents
    And the product stock decreased by 2

  Scenario: Overselling is rejected
    Given a product with stock 1
    When I order 5 units
    Then the API responds 409
