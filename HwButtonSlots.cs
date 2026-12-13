// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.

/*
 * HwButtonSlots: places a button that rides on top of whatever role the player has (WEB for every Impostor,
 * CHILL for every ghost) on the first HUD slot that is free right now. No fixed slot can be free for all roles:
 * lowerRowCenter alone is taken by Yoyo's admin table, several Unknown's Collection Impostors and the Poltergeist.
 * Same approach as UCButtonSlots in Unknown's Collection (which is internal there): every visible CustomButton and
 * the active vanilla HUD buttons count as occupied. The order keeps lowerRowCenter whenever nothing else uses it,
 * and leaves out the slots TOR reserves for the Impostors' vanilla buttons.
 */

using System.Collections.Generic;
using TheOtherRoles.Objects;
using UnityEngine;

namespace UnknownsHalloween {
    internal static class HwButtonSlots {
        private static readonly Vector3[] Slots = {
            CustomButton.ButtonPositions.lowerRowCenter,
            CustomButton.ButtonPositions.lowerRowLeft,
            CustomButton.ButtonPositions.upperRowFarLeft,
            CustomButton.ButtonPositions.upperRowLeft,
            CustomButton.ButtonPositions.highRowRight,
        };
        private static readonly Vector3 Fallback = CustomButton.ButtonPositions.highRowRight + new Vector3(0f, 0.6f, 0f);
        private const float Eps = 0.25f;
        private static readonly List<Vector3> taken = new();

        private static bool Same(Vector3 a, Vector3 b) => Mathf.Abs(a.x - b.x) < Eps && Mathf.Abs(a.y - b.y) < Eps;

        /// <summary>Moves a visible button to the first free slot (per frame is fine: it only compares a few positions).</summary>
        internal static void Place(CustomButton button) {
            if (button == null || button.actionButtonGameObject == null || !button.actionButtonGameObject.activeSelf) return;
            taken.Clear();
            foreach (var b in CustomButton.buttons) {
                if (b == null || b == button || b.mirror) continue;
                if (b.actionButtonGameObject == null || !b.actionButtonGameObject.activeSelf) continue;
                taken.Add(b.PositionOffset);
            }
            var hud = button.hudManager;
            if (hud != null && hud.UseButton != null) {
                Vector3 anchor = hud.UseButton.transform.localPosition;
                void Add(ActionButton v) { if (v != null && v.isActiveAndEnabled) taken.Add(v.transform.localPosition - anchor); }
                Add(hud.ImpostorVentButton); Add(hud.SabotageButton); Add(hud.AbilityButton); Add(hud.PetButton); Add(hud.KillButton);
            }
            Vector3 chosen = Fallback;
            foreach (var slot in Slots) {
                bool free = true;
                foreach (var t in taken) if (Same(t, slot)) { free = false; break; }
                if (free) { chosen = slot; break; }
            }
            button.PositionOffset = chosen;
        }
    }
}
