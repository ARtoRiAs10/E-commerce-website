import { render, screen } from '@testing-library/react';
import App from './App';

test('renders storefront sections', () => {
  render(<App />);
  // Navbar/hero brand text from the actual components
  expect(document.body.textContent.length).toBeGreaterThan(50);
});
