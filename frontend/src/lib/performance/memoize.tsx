import { memo, forwardRef, type ComponentType, type ForwardRefRenderFunction } from 'react'

export function memoWithDisplayName<T>(
  component: T,
  displayName: string
): T {
  const memoized = memo(component as any)
  ;(memoized as any).displayName = displayName
  return memoized as T
}

export function memoForwardRef<T, P = {}>(
  render: ForwardRefRenderFunction<T, any>,
  displayName: string,
  propsAreEqual?: (prev: any, next: any) => boolean
) {
  const wrapped = forwardRef(render)
  wrapped.displayName = displayName
  return memo(wrapped, propsAreEqual as any) as any
}

export function arePropsShallowEqual(prev: Record<string, any>, next: Record<string, any>): boolean {
  const prevKeys = Object.keys(prev)
  const nextKeys = Object.keys(next)
  if (prevKeys.length !== nextKeys.length) return false
  for (const key of prevKeys) {
    if (prev[key] !== next[key]) return false
  }
  return true
}

export function arePropsDeepEqual(prev: Record<string, any>, next: Record<string, any>): boolean {
  try {
    return JSON.stringify(prev) === JSON.stringify(next)
  } catch {
    return arePropsShallowEqual(prev, next)
  }
}

export function memoDeep<T>(component: ComponentType<T>, displayName: string) {
  const memoized = memo(component, arePropsDeepEqual as any)
  ;(memoized as any).displayName = displayName
  return memoized
}
