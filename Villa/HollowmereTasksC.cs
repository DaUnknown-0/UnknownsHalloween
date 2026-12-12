// Unknown's Halloween - Copyright (C) 2026 DaUnknown-0
// Licensed under GPL-3.0-or-later. See LICENSE for details.
//
// Neue Minispiele auf Hollowmere Manor, Gruppe C (11.12.2026): neun Aufgaben und der Scan laufen auf Atlas-Bausteinen
// (AtlasManorC_*.cs) in einem eigenen Halloween-Kleid fuer das Horrorfilm-Set in der Spukvilla: Kunstblut in der Maskenwerkstatt,
// Kanister und Generator auf dem Hof hinter dem Set, Wintergarten mit Fleischfressern, Lagerfeuer im Crew Camp, Catering-Tisch,
// Schutzkerzen im Salzkreis, Schminkspiegel statt Ofenecke. Apply schaltet die Bausteine ein (HollowmereTaskKit.Use prueft, ob
// Atlas die Art kennt; sonst bleibt der bisherige Eintrag aus HollowmereMap.CustomTasks) und traegt Bilder und Texte ein.
// Bilder: Resources/villa/task_hm_<art>_<teil>.png, gleiche Masse und Anker wie das Winter-Gegenstueck; erzeugt mit
// tools/hm_tasks_c (Prompts, gen_all.sh fuer die H3-Rohbilder in _rework/winter/roh/HC, bau_bilder.py schneidet, zeichnet und
// passt ein). Szenen teilen sich wie auf der Winterkarte: Hof fuer Pumpe, Trichter und Seilzug, Wintergarten fuer Giessen und
// Fuettern.

using UnknownsAtlas;

namespace UnknownsHalloween;

internal static class HollowmereTasksC
{
    internal static void Apply(AtlasMapDef d)
    {
        // Mix the Fake Blood (Maskenwerkstatt): Sirup, rote Lebensmittelfarbe und Kakao nach der Rezeptkarte der Maske
        if (HollowmereTaskKit.Use(d, TaskTypes.InspectSample, "recipe", "Mix the Fake Blood"))
        {
            HollowmereTaskKit.Own(d, "recipe", "pot", "card", "ing0", "ing1", "ing2", "ladle", "spoon", "scene", "fill", "gloss", "trivet");
            HollowmereTaskKit.Text(d, "recipe", ("POUR AS THE CARD SAYS", "POUR AS THE RECIPE SAYS"), ("STEEPING", "THICKENING"),
                ("LET IT STEEP", "LET IT THICKEN"), ("READY TO TASTE", "READY FOR THE CLOSE-UP"),
                ("MATCH THE SAMPLE", "MATCH THE BLOOD SAMPLE"), ("PERFECT BATCH", "PERFECTLY GORY"));
        }

        // Refuel the Generators: Kanister an der Handpumpe auf dem Hof fuellen (Schwengel voller Spinnweben), dann am
        // Set-Generator eintrichtern. Der Generator-Schritt laeuft unter der Art "handpump" (Fabrik: ungerade Schritte).
        if (HollowmereTaskKit.Use(d, TaskTypes.FuelEngines, "handpump", "Refuel the Generators"))
        {
            HollowmereTaskKit.Own(d, "handpump", "pump", "handle", "can", "ice", "scene");
            HollowmereTaskKit.Art(d, "handpump", ("task_funnel_can.png", "task_hm_funnel_can.png"),
                ("task_funnel_generator.png", "task_hm_funnel_generator.png"), ("task_funnel_funnel.png", "task_hm_funnel_funnel.png"),
                ("task_funnel_scene.png", "task_hm_handpump_scene.png"));
            HollowmereTaskKit.Text(d, "handpump", ("FROZEN! PULL AGAIN", "COBWEBS! PULL AGAIN"));
        }
        if (HollowmereTaskKit.Knows("funnel"))
        {
            HollowmereTaskKit.Own(d, "funnel", "can", "generator", "funnel");
            HollowmereTaskKit.Art(d, "funnel", ("task_funnel_scene.png", "task_hm_handpump_scene.png"));
        }

        // Water the Plants: Wintergarten der Villa, welke Totenrose, Fliegenfalle und Kuerbisranke
        if (HollowmereTaskKit.Use(d, TaskTypes.FixShower, "measure", "Water the Plants"))
            HollowmereTaskKit.Own(d, "measure", "tap", "can", "pot", "plant0", "plant1", "plant2", "scene", "window", "wet");

        // Feed the Plant: die Riesenpflanze schnappt nach dem Fleisch an der Zange (Szene: derselbe Wintergarten)
        if (HollowmereTaskKit.Use(d, TaskTypes.PickUpTowels, "snap", "Feed the Plant"))
        {
            HollowmereTaskKit.Own(d, "snap", "stem", "head_open", "head_shut", "tongs", "meat", "plate");
            HollowmereTaskKit.Art(d, "snap", ("task_snap_scene.png", "task_hm_measure_scene.png"));
        }

        // Roast Marshmallows: Lagerfeuer des Crew Camps hinter der Villa
        if (HollowmereTaskKit.Use(d, TaskTypes.CleanToilet, "stickroast", "Roast Marshmallows"))
            HollowmereTaskKit.Own(d, "stickroast", "fire", "stick", "top", "bottom", "flame", "scene");

        // Tune the Generator: Seilzug-Generator des Filmsets; zwei Traeger (PutAwayPistols in der grossen, AlignEngineOutput in
        // der kleinen Villa, die Karte wirft den jeweils anderen aus den Listen). Szene: derselbe Hof wie die Pumpe.
        bool pull = HollowmereTaskKit.Use(d, TaskTypes.PutAwayPistols, "pullstart", "Tune the Generator");
        pull |= HollowmereTaskKit.Use(d, TaskTypes.AlignEngineOutput, "pullstart", "Tune the Generator");
        if (pull)
        {
            HollowmereTaskKit.Own(d, "pullstart", "engine", "grip", "choke", "gauge", "lever", "dial", "needle");
            HollowmereTaskKit.Art(d, "pullstart", ("task_pullstart_scene.png", "task_hm_handpump_scene.png"));
        }

        // Grab Lunch: Catering-Tisch am Set, Kaffee aus dem Spender, Sahne, Candy Corn oder Fledermauskeks nach dem Zettel
        if (HollowmereTaskKit.Use(d, TaskTypes.PolishRuby, "orders", "Grab Lunch"))
        {
            HollowmereTaskKit.Own(d, "orders", "dispenser", "lever", "cup", "top0", "top1", "top2", "slip", "tray", "scene", "fill");
            HollowmereTaskKit.Text(d, "orders", ("COCOA IS SERVED", "LUNCH IS SERVED"));
        }

        // Light the Ward Candles: vier Schutzkerzen hinter dem Salzkreis (der Welt-Effekt aus HollowmereMap.AddTaskFx bleibt)
        if (HollowmereTaskKit.Use(d, TaskTypes.PrimeShields, "matchlight", "Light the Ward Candles"))
        {
            HollowmereTaskKit.Own(d, "matchlight", "wreath", "candle", "box", "match", "flame", "scene");
            HollowmereTaskKit.Text(d, "matchlight", ("ALL FOUR ARE BURNING", "THE WARD HOLDS"));
        }

        // Makeup Check: Kleid ueber dem Scan des Spiels (Schminkspiegel mit Gluehbirnen; Staub und Spinnweben auf dem Spiegel
        // verschwinden mit dem Scan). Nur mit Atlas ab WmWarmupSkin; aelteres Atlas liest die Eintraege nicht.
        if (typeof(AtlasMapDef).Assembly.GetType("UnknownsAtlas.WmWarmupSkin") != null)
            HollowmereTaskKit.Own(d, "warmup", "scene", "frost");
    }
}
