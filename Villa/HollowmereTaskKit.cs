// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// HollowmereTaskKit - Helfer fuer die neuen Minispiele auf Hollowmere Manor (11.12.2026). Die Bausteine liegen in
// Unknown's Atlas; ein aelteres Atlas kennt die neuen Arten nicht und wuerde das Minispiel sofort schliessen. Deshalb
// schaltet die Karte eine Art nur ein, wenn Atlas sie kennt (AtlasMinigame.Knows, per Reflection, weil es die Methode
// erst ab diesem Stand gibt); sonst bleibt der bisherige Eintrag aus HollowmereMap.CustomTasks stehen.
// Bilder: Resources/villa/task_hm_<art>_<teil>.png (kommen mit dem Paket villa_map.hwp; Testbau: -p:HwDevTaskArt=true).
// Der Baustein fragt task_<art>_<teil>.png, die Zuordnung in TaskArt leitet auf die Datei der Karte um.

using System.Reflection;
using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HollowmereTaskKit
{
    private static MethodInfo _knows;
    private static bool _looked;

    /// <summary>Kennt das installierte Atlas diese Baustein-Art?</summary>
    internal static bool Knows(string kind)
    {
        try
        {
            if (!_looked)
            {
                _looked = true;
                _knows = typeof(AtlasMapDef).Assembly.GetType("UnknownsAtlas.AtlasMinigame")
                    ?.GetMethod("Knows", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
            }
            return _knows != null && (bool)_knows.Invoke(null, new object[] { kind });
        }
        catch { return false; }
    }

    /// <summary>Neues Minispiel fuer eine Aufgabe einschalten, wenn Atlas die Art kennt; optional neuer Aufgabenname.
    /// Liefert, ob eingeschaltet wurde (dann lohnen sich die TaskArt/TaskText-Eintraege).</summary>
    internal static bool Use(AtlasMapDef d, TaskTypes task, string kind, string name = null)
    {
        if (d == null || !Knows(kind)) return false;
        d.CustomTasks[task] = kind;
        if (name != null) d.TaskNames[task] = name;
        return true;
    }

    /// <summary>Bilder eines Bausteins fuer diese Karte: "kind:datei_im_baustein" -> eigene Datei.</summary>
    internal static void Art(AtlasMapDef d, string kind, params (string From, string To)[] files)
    {
        foreach (var (from, to) in files) d.TaskArt[kind + ":" + from] = to;
    }

    /// <summary>Kurzform: task_&lt;art&gt;_&lt;teil&gt;.png -> task_hm_&lt;art&gt;_&lt;teil&gt;.png fuer jedes genannte Teil.</summary>
    internal static void Own(AtlasMapDef d, string kind, params string[] parts)
    {
        foreach (var p in parts) d.TaskArt[$"{kind}:task_{kind}_{p}.png"] = $"task_hm_{kind}_{p}.png";
    }

    /// <summary>Texte eines Bausteins fuer diese Karte: "kind:TEXT IM BAUSTEIN" -> eigener Text.</summary>
    internal static void Text(AtlasMapDef d, string kind, params (string From, string To)[] texts)
    {
        foreach (var (from, to) in texts) d.TaskText[kind + ":" + from] = to;
    }
}
