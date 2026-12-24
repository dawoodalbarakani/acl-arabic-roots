import * as React from 'react'; import { cn } from '@/lib-utils';
export function Badge({className,...p}:React.HTMLAttributes<HTMLSpanElement>){return <span className={cn('inline-flex items-center rounded-full border border-transparent bg-secondary px-2.5 py-1 text-xs font-medium text-secondary-foreground',className)} {...p}/>}
