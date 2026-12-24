import * as React from 'react';
import { Slot } from '@radix-ui/react-slot';
import { cva, type VariantProps } from 'class-variance-authority';
import { cn } from '@/lib-utils';
const variants = cva('inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-xl text-sm font-semibold transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring disabled:pointer-events-none disabled:opacity-50', { variants: { variant: { default:'bg-primary text-primary-foreground shadow-sm hover:bg-primary/90', secondary:'bg-secondary text-secondary-foreground hover:bg-secondary/80', outline:'border border-border bg-card hover:bg-muted', ghost:'hover:bg-muted' }, size: { default:'h-10 px-4 py-2', sm:'h-9 rounded-lg px-3', lg:'h-12 px-6', icon:'size-10' } }, defaultVariants:{variant:'default',size:'default'} });
export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement>, VariantProps<typeof variants> { asChild?: boolean }
export function Button({className,variant,size,asChild=false,...props}:ButtonProps) { const C=asChild?Slot:'button'; return <C className={cn(variants({variant,size,className}))} {...props}/>; }
