// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
// Based on The Other Roles (https://github.com/TheOtherRolesAU/TheOtherRoles), GPL-3.0.

/*
 * HwRoleLoss - whoever loses his role loses the Xenomorph or the Banshee too (B01, 2026-12-26).
 *
 * A Jackal who recruits somebody, the Eraser, the Mixer and the Shifter only knew the roles of The Other Roles (and the
 * ones Unknown's Collection cleans up itself). A recruited Xenomorph stayed Xenomorph and Sidekick at the same time: his
 * end-of-game guard held the round open while the living Jackal kept him from winning, so nobody won at all.
 *
 * Unknown's Collection announces the loss on the host (UCRoleLoss.Lost, after The Other Roles took the role). The host
 * answers with the ordinary message "nobody has this role" (id 255), which every version understands, and each client
 * clears the button, the costume and a running scream there (ApplySet).
 *
 * The event is looked up by name: with an older Unknown's Collection there is none, then this file listens to TOR's
 * erasePlayerRoles itself (Sidekick and Eraser both go through it).
 */

using System;
using System.Reflection;
using HarmonyLib;
using TheOtherRoles;
using UnknownsCollection;

namespace UnknownsHalloween {
    internal static class HwRoleLoss {
        private const string LogPrefix = "[Halloween/RoleLoss]";

        internal static void Register() {
            try {
                var type = typeof(UCPromotion).Assembly.GetType("UnknownsCollection.UCRoleLoss");
                var lost = type?.GetEvent("Lost", BindingFlags.Public | BindingFlags.Static);
                var args = lost?.EventHandlerType?.GetGenericArguments();
                if (args != null && args.Length == 2 && args[0] == typeof(byte)) {
                    var handler = typeof(HwRoleLoss).GetMethod(nameof(OnLost), BindingFlags.NonPublic | BindingFlags.Static).MakeGenericMethod(args[1]);
                    lost.AddEventHandler(null, Delegate.CreateDelegate(lost.EventHandlerType, handler));
                    HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} listening to Unknown's Collection.");
                    return;
                }
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} no event from Unknown's Collection: {e.Message}"); }
            try {
                var erase = AccessTools.Method(typeof(RPCProcedure), nameof(RPCProcedure.erasePlayerRoles));
                new Harmony("daunknown.unknownshalloween.roleloss").Patch(erase, postfix: new HarmonyMethod(typeof(HwRoleLoss), nameof(ErasedPostfix)));
                HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} older Unknown's Collection: listening to The Other Roles.");
            } catch (Exception e) { HalloweenPlugin.Logger?.LogError($"{LogPrefix} registration failed: {e}"); }
        }

        private static void OnLost<TCause>(byte playerId, TCause cause) => Lose(playerId, cause?.ToString() ?? "?");

        private static void ErasedPostfix(byte playerId) {
            try {
                var p = Helpers.playerById(playerId);
                if (p == null || !p.canBeErased()) return;             // TOR refused
                Lose(playerId, "erased");
            } catch (Exception e) { HalloweenPlugin.Logger?.LogWarning($"{LogPrefix} {e.Message}"); }
        }

        // host only: one computer decides, the others hear it through the role's own message
        private static void Lose(byte playerId, string cause) {
            var ac = AmongUsClient.Instance;
            if (ac == null || !ac.AmHost) return;
            if (Xenomorph.active && Xenomorph.xenomorph != null && Xenomorph.xenomorph.PlayerId == playerId) {
                HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} player {playerId} is no longer the Xenomorph ({cause}).");
                Xenomorph.SendSetXenomorph(byte.MaxValue);
            }
            if (Banshee.active && Banshee.banshee != null && Banshee.banshee.PlayerId == playerId) {
                HalloweenPlugin.Logger?.LogInfo($"{LogPrefix} player {playerId} is no longer the Banshee ({cause}).");
                Banshee.SendSetBanshee(byte.MaxValue);
            }
        }
    }
}
