import React from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { Loader2 } from 'lucide-react';

function cn(...inputs) {

  return twMerge(clsx(inputs));
}

const buttonVariants = {
  primary: 'bg-blue-600 hover:bg-blue-700 text-white shadow-lg shadow-blue-900/20',
  secondary: 'bg-zinc-800 hover:bg-zinc-700 text-white shadow-lg shadow-zinc-900/20',
  accent: 'bg-purple-600 hover:bg-purple-700 text-white shadow-lg shadow-purple-900/20',
  outline: 'border-2 border-blue-600 text-blue-400 hover:bg-blue-900/20',
  ghost: 'hover:bg-zinc-800 text-slate-300 hover:text-white',
  danger: 'bg-red-600 hover:bg-red-700 text-white shadow-lg shadow-red-900/20',
  success: 'bg-green-600 hover:bg-green-700 text-white shadow-lg shadow-green-900/20',
};

const buttonSizes = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-base',
  lg: 'px-6 py-3 text-lg',
  xl: 'px-8 py-4 text-xl',
};

export function Button({
  children,
  variant = 'primary',
  size = 'md',
  className,
  isLoading = false,
  disabled = false,
  leftIcon,
  rightIcon,
  fullWidth = false,
  rounded = 'xl',
  ...props
}) {
  return (
    <button
      className={cn(
        'inline-flex items-center justify-center gap-2 font-semibold transition-all duration-200',
        'focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500',
        'disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:transform-none',
        'active:scale-95 hover:scale-[1.02]',
        buttonVariants[variant],
        buttonSizes[size],
        fullWidth && 'w-full',
        rounded === 'full' ? 'rounded-full' : `rounded-${rounded}`,
        className
      )}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading && <Loader2 className="w-4 h-4 animate-spin" />}
      {!isLoading && leftIcon}
      {children}
      {!isLoading && rightIcon}
    </button>
  );
}

export default Button;
