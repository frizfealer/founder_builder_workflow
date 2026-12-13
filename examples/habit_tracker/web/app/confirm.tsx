"use client";

import { useEffect, useRef } from "react";

// A question the user answers before a change is sent, as restoring and deleting a habit ask (spec.md, "Build step 3,
// slice 4", point 2; rule 14).

/**
 * A modal dialog named by `question`, shown while it is given, with the buttons "Cancel", which has the focus, and
 * `confirmLabel`. Only a click on `confirmLabel` calls `confirm`; "Cancel" or the Escape key calls `cancel`.
 */
export function ConfirmDialog({ question, confirmLabel, busy, confirm, cancel }: {
  question: string | null;
  confirmLabel: string;
  busy: boolean;
  confirm: () => void;
  cancel: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const shown = dialog.current!;
    if (question !== null && !shown.open) shown.showModal();
    else if (question === null && shown.open) shown.close();
  }, [question]);

  return (
    <dialog ref={dialog} className="confirm" aria-labelledby="confirm-question" onClose={cancel}>
      {question !== null && (
        <>
          <p id="confirm-question">{question}</p>
          <div className="actions">
            <button type="button" onClick={cancel}>Cancel</button>
            <button type="button" className="primary" disabled={busy} onClick={confirm}>{confirmLabel}</button>
          </div>
        </>
      )}
    </dialog>
  );
}
