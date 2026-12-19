// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// Kartenkorrekturen ohne neue DLL (19.12.2026): meldet bei Unknown's Atlas an, dass die Karten dieses Plugins ihre
// Korrekturen aus live/<key>.json im eigenen Asset-Repo lesen (Atlas AtlasLive). Braucht Atlas 1.2.1 (API 3); mit
// einem aelteren Atlas bleibt es bei den eingebauten Karten.

using System;
using System.Runtime.CompilerServices;
using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HalloweenLive
{
    internal const string Repo = "DaUnknown-0/UnknownsHalloween-Assets";

    internal static void Source(string key)
    {
        try { Set(key); }
        catch (Exception e) { HalloweenPlugin.Logger.LogWarning($"[Halloween/Live] {key}: map corrections need Unknown's Atlas 1.2.1 or newer ({e.GetType().Name})"); }
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    private static void Set(string key) => AtlasMaps.SetLiveSource(key, Repo);
}
