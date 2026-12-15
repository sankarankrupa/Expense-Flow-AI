import { describe, expect, it } from 'vitest'
import { currentMonth, formatMoney, usagePercent, usageState } from '../format.js'

describe('format', () => {
  it('formats rupees in the en-IN locale', () => {
    expect(formatMoney(1250.5)).toBe('₹1,250.50')
    expect(formatMoney(10000)).toBe('₹10,000.00')
    expect(formatMoney(0)).toBe('₹0.00')
  })

  it('currentMonth returns YYYY-MM with zero padding', () => {
    expect(currentMonth(new Date(2026, 11, 15))).toBe('2026-12')
    expect(currentMonth(new Date(2027, 0, 3))).toBe('2027-01')
    expect(currentMonth()).toMatch(/^\d{4}-\d{2}$/)
  })

  it('usagePercent is a capped whole percent', () => {
    expect(usagePercent(2500, 10000)).toBe(25)
    expect(usagePercent(7999, 10000)).toBe(79)
    expect(usagePercent(12000, 10000)).toBe(100)
    expect(usagePercent(5, 0)).toBe(0)
  })

  it('usageState switches at 80 and 100 percent', () => {
    expect(usageState(79)).toBe('ok')
    expect(usageState(80)).toBe('warn')
    expect(usageState(99)).toBe('warn')
    expect(usageState(100)).toBe('full')
  })
})
