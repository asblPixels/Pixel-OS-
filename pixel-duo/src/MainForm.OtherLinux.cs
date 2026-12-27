using System;
using System.Linq;
using System.Threading.Tasks;
using static Hop.Theme;

namespace Hop
{
    sealed partial class MainForm
    {
        // --- Another Linux (Pond) ----------------------------------------------------------

        /// <summary>The startup entries left alone, because they may be how another system starts.</summary>
        static string KeptNote(string[] kept) => kept != null && kept.Length > 0
            ? $" {string.Join(", ", kept)} reste dans le menu de démarrage, faute de savoir si cela appartient à ce Linux."
            : "";

        void ShowRemoveOther()
        {
            string name = startup.OtherName;
            string[] partitions = startup.OtherPartitions ?? new string[0];
            steps.Set(partitions, new[] { "Sauvegardez d'abord ce que vous voulez garder." });
            Arrange(new[]
            {
                new[] { Run.Gray("Retirer"), Run.Black(name) },
                new[] { Run.Gray("et libérer"), Run.Black(startup.OtherGB + " Go") },
            }, $"Toutes les partitions Linux de ce disque seront supprimées, avec tout leur contenu, y compris vos fichiers. {name} disparaîtra aussi du menu de démarrage. Windows reste.{KeptNote(startup.OtherKept)}",
                Secondary, steps, 12);
            Footer("Retour", ShowChoose, partitions.Length > 1 ? $"Supprimer {partitions.Length} partitions" : "Retirer " + name, () => _ = RemoveOtherAsync());
        }

        async Task RemoveOtherAsync()
        {
            string name = startup.OtherName, selection = startup.OtherSelection;
            int freed = startup.OtherGB;
            bool onWindowsDisk = startup.OtherOnWindowsDisk;
            string kept = KeptNote(startup.OtherKept);
            BeginWork(new[] { new[] { Run.Gray("Retrait de"), Run.Black(name) } }, "Démarrage…");
            Exception failed = null;
            try
            {
                await StopBackgroundMeasureAsync();
                await engine.RemoveOtherSystemAsync(selection);
            }
            catch (Exception ex) { failed = ex; }
            // Reading the PC again is its own step: failing at that says nothing about the removal.
            bool looked = true;
            try { await ReloadAsync(); }
            catch (Exception) { looked = false; }
            EndWork();

            bool gone = looked && startup.OtherSelection != selection;
            if (!gone)
            {
                string why = failed != null ? Describe(failed)
                    : looked ? "Les partitions sont toujours là, et Windows n'a pas dit pourquoi."
                    : "Résultat inconnu. Rouvrez Pixel Duo pour vérifier.";
                Arrange(new[] { new[] { Run.Gray("Couldn't remove"), Run.Black(name) } }, why, Danger, null, 0);
                Footer("Retour", ShowChoose, "Réessayer", looked && startup.OtherGB > 0 ? () => _ = RemoveOtherAsync() : (Action)null);
                return;
            }
            string partly = failed == null ? "" : $" Ses partitions sont supprimées, mais le rangement n'est pas terminé : {Describe(failed)}";
            var windows = startup.Drives.FirstOrDefault(d => d.IsWindows);
            if (onWindowsDisk && windows != null && windows.TailFreeGB > 0)
            {
                Arrange(new[] { new[] { Run.Black(name), Run.Gray("est retiré.") } },
                    $"{freed} Go sont libres. Utilisez-les pour Pixel OS, ou rendez-les à Windows.{kept}{partly}", Secondary, null, 0);
                target = windows;
                measureError = null;   // whatever the drive chosen before couldn't say isn't about this one
                Footer(null, null, "Pour Pixel OS", ShowChoose, "Rendre à Windows", () => _ = ExpandWindowsAsync());
            }
            else
            {
                Arrange(new[] { new[] { Run.Black(name), Run.Gray("est retiré.") } }, $"{freed} Go sont libres sur ce disque.{kept}{partly}", Secondary, null, 0);
                // It isn't next to any drive, so Linux can only have it as free space.
                var gap = startup.Drives.Where(d => d.IsFreeSpace).OrderByDescending(d => d.UsableGB).FirstOrDefault();
                if (onWindowsDisk && gap != null) { target = gap; measureError = null; }
                Footer(null, null, "Terminé", ShowChoose);
            }
        }

        async Task ExpandWindowsAsync()
        {
            string id = target.Id, title = target.Title, owner = target.IsWindows ? "Windows" : target.InSentence;
            string heading = target.IsWindows ? "Windows" : target.Title;
            int before = target.SizeGB;
            BeginWork(new[] { new[] { Run.Gray("Place rendue à"), Run.Black(owner) } }, "Démarrage…");
            Exception failed = null;
            try
            {
                await StopBackgroundMeasureAsync();
                await engine.ExpandWindowsAsync(id);
            }
            catch (Exception ex) { failed = ex; }
            bool looked = true;
            try { await ReloadAsync(); }
            catch (Exception) { looked = false; }
            EndWork();

            var row = looked ? startup.Drives.FirstOrDefault(d => d.Id == id) : null;
            if (failed == null && row != null && row.SizeGB > before)
            {
                Arrange(new[] { new[] { Run.Black(heading), Run.Gray("a récupéré la place.") } }, $"{title} fait maintenant {row.SizeGB} Go.", Secondary, null, 0);
                Footer("Recommencer", ShowChoose, "Fermer", Close);
                return;
            }
            string why = failed != null ? Describe(failed)
                : row != null ? $"{title} fait toujours {row.SizeGB} Go, et Windows n'a pas dit pourquoi."
                : "Résultat inconnu. Rouvrez Pixel Duo pour vérifier.";
            Arrange(new[] { new[] { Run.Gray("Place non rendue à"), Run.Black(owner) } }, why, Danger, null, 0);
            Footer(null, null, "Pour Pixel OS", ShowChoose, "Réessayer", () => _ = ExpandWindowsAsync());
        }
    }
}
