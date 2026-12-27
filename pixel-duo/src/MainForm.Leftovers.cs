using System;
using System.Threading.Tasks;
using static Hop.Theme;

namespace Hop
{
    sealed partial class MainForm
    {
        // --- What earlier systems left -------------------------------------------------------

        /// <summary>
        /// A second link on the first screen, when there's something to clear and room to say so. Startup files
        /// come first: they can stop the next install, and old downloads only take space.
        /// </summary>
        void OfferLeftovers()
        {
            if (startup.StartupToRestore != null) FooterSecondLink("Remettre les fichiers de démarrage", ShowRestoreStartup);
            else if (startup.OldStartup != null) FooterSecondLink(startup.OldStartup.Amount > 0 ? $"Effacer les anciens fichiers de démarrage ({startup.OldStartup.Amount:0} Mo)" : "Effacer les anciennes entrées", ShowOldStartup);
            else if (startup.OldDownloads != null) FooterSecondLink($"Supprimer le téléchargement ({startup.OldDownloads.Amount:0.#} Go)", () => ShowOldDownloads(ShowChoose));
            else return;
            // A long link beside a long button. The other link's own job can be done first, and this comes back after it.
            int end = secondary.Visible ? secondary.Left : primary.Visible ? primary.Left : ClientSize.Width - S(Gutter);
            if (stepsLink.Right > end - S(16))
            {
                stepsLink.Visible = false;
                onStepsLink = null;
            }
        }

        void ShowOldStartup()
        {
            var old = startup.OldStartup;
            if (old == null) { ShowChoose(); return; }
            steps.Set(old.Items, new[] { "Une copie est gardée 30 jours, au cas où leur Linux réapparaîtrait." });
            Arrange(new[] { new[] { Run.Gray("Effacer"), Run.Black("les anciens fichiers") } },
                "Le Linux de ces fichiers est introuvable. S'il est sur un disque débranché, rebranchez-le et rouvrez Pixel Duo. S'il n'existe plus, effacez-les. Les fichiers de Windows restent.",
                Secondary, steps, 24);
            Footer("Retour", ShowChoose, "Effacer", () => _ = ClearOldStartupAsync(old));
        }

        Task ClearOldStartupAsync(Leftover old) => WorkThenChooseAsync(
            new[] { new[] { Run.Gray("Effacement"), Run.Black("en cours") } },
            async () => { await StopBackgroundMeasureAsync(); await engine.RemoveOldStartupAsync(old.Selection); },
            ex => ShowCouldntClear("old startup files", ex));

        void ShowRestoreStartup()
        {
            var copy = startup.StartupToRestore;
            if (copy == null) { ShowChoose(); return; }
            steps.Set(copy.Items, null);
            Arrange(new[] { new[] { Run.Gray("Remettre"), Run.Black("les fichiers de démarrage") } },
                "Ces fichiers avaient été effacés car leur Linux était introuvable. Il est là maintenant et peut en avoir besoin.", Secondary, steps, 24);
            Footer("Retour", ShowChoose, "Les remettre", () => _ = WorkThenChooseAsync(
                new[] { new[] { Run.Gray("Remise en place"), Run.Black("des fichiers") } },
                async () => { await StopBackgroundMeasureAsync(); await engine.RestoreOldStartupAsync(copy.Selection); },
                ShowCouldntRestore));
        }

        void ShowCouldntRestore(Exception ex)
        {
            Arrange(new[] { new[] { Run.Gray("Remise en place"), Run.Black("impossible") } }, Describe(ex), Danger, null, 0);
            Footer(ReportLink, () => _ = CopyReportAsync(), "Retour", () => _ = LookAgainAsync());
        }

        void ShowOldDownloads(Action goBack)
        {
            var old = startup.OldDownloads;
            if (old == null) { goBack(); return; }
            steps.Set(old.Items, null);
            Arrange(new[]
            {
                new[] { Run.Gray("Supprimer"), Run.Black("le téléchargement") },
                new[] { Run.Gray("et libérer"), Run.Black($"{old.Amount:0.#} Go") },
            }, "Ce fichier a servi à l'installation. Pixel OS n'en a plus besoin, et il peut être retéléchargé.", Secondary, steps, 24);
            Footer("Retour", goBack, "Supprimer", () => _ = DeleteOldDownloadsAsync(old));
        }

        Task DeleteOldDownloadsAsync(Leftover old) => WorkThenChooseAsync(
            new[] { new[] { Run.Gray("Suppression"), Run.Black("en cours") } },
            async () => { await StopBackgroundMeasureAsync(); await engine.RemoveOldDownloadsAsync(old.Selection); },
            ex => ShowCouldntClear("old downloads", ex));

        /// <summary>Some of it may have gone, so going back reads the PC again.</summary>
        void ShowCouldntClear(string what, Exception ex)
        {
            Arrange(new[] { new[] { Run.Gray("Couldn't clear"), Run.Black(what) } }, Describe(ex), Danger, null, 0);
            Footer(ReportLink, () => _ = CopyReportAsync(), "Retour", () => _ = LookAgainAsync());
        }

        Task LookAgainAsync()
        {
            BeginReading(new[] { new[] { Run.Gray("Vérification"), Run.Black("de ce PC") } }, "Lecture du disque et du menu de démarrage.");
            return ReloadThenChooseAsync();
        }

        // --- A startup partition marked as something else --------------------------------------

        void ShowRepairEsp(Action notNow)
        {
            Arrange(new[]
            {
                new[] { Run.Gray("La partition de démarrage"), Run.Black("de Windows") },
                new[] { Run.Gray("doit être réparée.") },
            }, "Elle porte un mauvais type. Windows démarre, mais ne peut pas l'ouvrir, et Pixel Duo en a besoin. Réparer corrige seulement ce type : son contenu ne change pas.",
                Secondary, null, 0);
            Footer(ReportLink, () => _ = CopyReportAsync(), "Réparer", () => _ = RepairEspAsync(), "Pas maintenant", notNow);
        }

        Task RepairEspAsync() => WorkThenChooseAsync(
            new[] { new[] { Run.Gray("Réparation"), Run.Black("en cours") } },
            async () => { await StopBackgroundMeasureAsync(); await engine.RepairEspAsync(); },
            ex => ShowCouldntRepairEsp(ex));

        void ShowCouldntRepairEsp(Exception ex)
        {
            Arrange(new[] { new[] { Run.Gray("Partition de démarrage :"), Run.Black("à vérifier.") } }, Describe(ex), Secondary, null, 0);
            Footer(ReportLink, () => _ = CopyReportAsync(), "Retour", () => _ = LookAgainAsync());
        }
    }
}
