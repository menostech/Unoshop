"use client";

import { Component, type ReactNode } from "react";

export default class ViewerErrorBoundary extends Component<
  { onError: (message: string) => void; children: ReactNode },
  { hasError: boolean }
> {
  state = { hasError: false };

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error: unknown) {
    const message = error instanceof Error ? error.message : "Failed to load 3D model";
    this.props.onError(message);
  }

  render() {
    if (this.state.hasError) return null;
    return this.props.children;
  }
}
