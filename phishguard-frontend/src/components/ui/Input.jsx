import React, { forwardRef } from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { Eye, EyeOff, AlertCircle } from 'lucide-react';

function cn(...inputs) {
  return twMerge(clsx(inputs));
}

export const Input = forwardRef(({
  label,
  error,
  helperText,
  leftIcon,
  rightIcon,
  fullWidth = false,
  className,
  containerClassName,
  labelClassName,
  errorClassName,
  helperClassName,
  type = 'text',
  ...props
}, ref) => {
  return (
    <div className={cn('flex flex-col gap-1.5', fullWidth && 'w-full', containerClassName)}>
      {label && (
        <label className={cn('text-sm font-medium text-white', labelClassName)}>
          {label}
        </label>
      )}

      <div className="relative">
        {leftIcon && (
          <div className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400">
            {leftIcon}
          </div>
        )}

        <input
          ref={ref}
          type={type}
          className={cn(
            'w-full px-4 py-3 rounded-xl transition-all duration-200',
            'bg-zinc-950',
            'border border-zinc-800',
            'text-white',
            'placeholder:text-slate-500',
            'focus:outline-none focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500',
            'hover:border-blue-500',
            error && 'border-red-500 focus:border-red-500 focus:ring-red-500/50',
            leftIcon && 'pl-11',
            rightIcon && 'pr-11',
            className
          )}
          {...props}
        />

        {rightIcon && (
          <div className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400">
            {rightIcon}
          </div>
        )}
      </div>

      {error && (
        <div className={cn('flex items-center gap-1.5 text-sm text-red-500', errorClassName)}>
          <AlertCircle className="w-4 h-4" />
          <span>{error}</span>
        </div>
      )}

      {helperText && !error && (
        <p className={cn('text-sm text-slate-400', helperClassName)}>
          {helperText}
        </p>
      )}
    </div>
  );
});

Input.displayName = 'Input';

export function PasswordInput({
  showPassword,
  onTogglePassword,
  ...props
}) {
  return (
    <Input
      type={showPassword ? 'text' : 'password'}
      rightIcon={
        <button
          type="button"
          onClick={onTogglePassword}
          className="hover:text-primary-500 transition"
        >
          {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
        </button>
      }
      {...props}
    />
  );
}

export default Input;
