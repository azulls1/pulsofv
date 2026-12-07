import { HttpResourceRef } from '@angular/common/http';
import { computed, linkedSignal } from '@angular/core';

/** Lee un recurso sin propagar la excepción de value() y conserva el último valor durante una recarga. */
export function sinLanzar<T>(recurso: HttpResourceRef<T | undefined>) {
  const valor = linkedSignal({
    source: () => recurso.hasValue() ? recurso.value() : undefined,
    computation: (nuevo, anterior): T | undefined => nuevo ?? anterior?.value,
  });
  return {
    value: valor.asReadonly(),
    hasValue: computed(() => valor() !== undefined),
    error: recurso.error,
    isLoading: recurso.isLoading,
    reload: () => recurso.reload(),
  };
}
