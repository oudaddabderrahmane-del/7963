export const tokens = {
  colors: {
    bg: '#090909',
    card: '#111111',
    surface: '#1A1A1A',
    text: '#EAEAEA',
    muted: '#8F8F8F',
    subtle: '#6F6F6F',
    border: 'rgba(255,255,255,0.08)',
    borderHover: 'rgba(255,255,255,0.12)',
    glass: 'rgba(255,255,255,0.03)',
    glassHover: 'rgba(255,255,255,0.05)',
    gradient: {
      from: '#0A0A0A',
      via: '#111',
      to: '#0A0A0A',
    },
  },
  radius: {
    sm: '0.5rem',
    md: '0.75rem',
    lg: '1rem',
    xl: '1.25rem',
    '2xl': '1.5rem',
    '3xl': '2rem',
  },
  animation: {
    fast: '150ms',
    normal: '200ms',
    slow: '300ms',
    spring: {
      type: 'spring' as const,
      damping: 25,
      stiffness: 300,
    },
  },
  shadow: {
    card: '0 1px 3px rgba(0,0,0,0.3)',
    elevated: '0 4px 12px rgba(0,0,0,0.4)',
    modal: '0 20px 60px rgba(0,0,0,0.5)',
  },
  typography: {
    fontFamily: {
      sans: 'var(--font-inter)',
      mono: 'var(--font-mono)',
    },
    fontSize: {
      xs: '0.75rem',
      sm: '0.875rem',
      base: '1rem',
      lg: '1.125rem',
      xl: '1.25rem',
      '2xl': '1.5rem',
      '3xl': '2rem',
    },
  },
  spacing: {
    card: '1.25rem',
    section: '2.5rem',
    page: '4rem',
  },
}
