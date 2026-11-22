export function alpha(x: number) {
  return x + 1;
}

export class Beta {
  method(): string {
    return "b";
  }
}

const r = alphaRenamed(2);
