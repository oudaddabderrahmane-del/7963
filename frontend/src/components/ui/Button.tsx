'use client'

import { forwardRef, type ReactNode } from 'react'
import { motion, type HTMLMotionProps } from 'framer-motion'
import { clsx } from 'clsx'

type ButtonVariant = 'primary' | 'crimson' | 'secondary' | 'ghost' | 'outline' | 'neon'
type ButtonSize = 'sm' | 'md' | 'lg' | 'xl'

interface ButtonProps extends Omit<HTMLMotionProps<'button'>, 'size' | 'children'> {
  variant?: ButtonVariant
  size?: ButtonSize
  loading?: boolean
  icon?: React.ReactNode
  iconPosition?: 'left' | 'right'
  fullWidth?: boolean
  children?: ReactNode
}

const variantStyles: Record<ButtonVariant, string> = {
  primary:
    'bg-gradient-to-r from-electric-blue-400 to-blue-500 text-black font-bold hover:shadow-[0_0_30px_rgba(0,212,255,0.3)]',
  crimson:
    'bg-gradient-to-r from-crimson-400 to-red-600 text-white font-bold hover:shadow-[0_0_30px_rgba(255,0,64,0.3)]',
  secondary:
    'bg-carbon-900 border border-electric-blue-400/30 text-white hover:bg-electric-blue-400/10 hover:border-electric-blue-400/50',
  ghost:
    'text-gray-500 hover:text-white hover:bg-electric-blue-400/5 border border-transparent hover:border-electric-blue-400/20',
  outline:
    'border border-white/20 text-gray-400 hover:text-white hover:border-electric-blue-400/40 hover:bg-electric-blue-400/5',
  neon:
    'bg-black border-2 border-electric-blue-400 text-electric-blue-400 font-bold hover:bg-electric-blue-400 hover:text-black hover:shadow-[0_0_30px_rgba(0,212,255,0.3)]',
}

const sizeStyles: Record<ButtonSize, string> = {
  sm: 'px-4 py-2 text-xs gap-1.5',
  md: 'px-6 py-3 text-sm gap-2',
  lg: 'px-8 py-4 text-base gap-2.5',
  xl: 'px-10 py-5 text-lg gap-3',
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  (
    {
      variant = 'primary',
      size = 'md',
      loading = false,
      icon,
      iconPosition = 'left',
      fullWidth = false,
      className,
      children,
      disabled,
      ...props
    },
    ref
  ) => {
    return (
      <motion.button
        ref={ref}
        whileHover={{ scale: disabled ? 1 : 1.02 }}
        whileTap={{ scale: disabled ? 1 : 0.98 }}
        className={clsx(
          'relative inline-flex items-center justify-center rounded-lg font-semibold text-sm uppercase tracking-wider transition-all duration-300 focus:outline-none focus:ring-2 focus:ring-electric-blue-400/40 focus:ring-offset-2 focus:ring-offset-black',
          variantStyles[variant],
          sizeStyles[size],
          fullWidth && 'w-full',
          (disabled || loading) && 'opacity-50 cursor-not-allowed',
          className
        )}
        disabled={disabled || loading}
        {...props}
      >
        {loading && (
          <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
          </svg>
        )}
        {!loading && icon && iconPosition === 'left' && icon}
        {children}
        {!loading && icon && iconPosition === 'right' && icon}
      </motion.button>
    )
  }
)
Button.displayName = 'Button'
