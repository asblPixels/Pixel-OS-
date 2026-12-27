using System;
using System.Collections.Generic;
using System.Drawing;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Forms;
using static Hop.Theme;

namespace Hop
{
    sealed partial class MainForm
    {
        // --- Ready ---------------------------------------------------------------------------

        async Task ShowReadyAsync()
        {
            if (startup.CameBack) { await ShowCameBackAsync(); return; }

            int held = HoldScreen();
            InstallSteps installSteps;
            try { installSteps = await engine.GetStepsAsync(); }
            catch (Exception ex)
            {
                if (ReleaseScreen(held)) ShowBlocked(Describe(ex));
                return;
            }
            if (!ReleaseScreen(held)) return;

            steps.Set(installSteps.Steps, installSteps.Notes);
            Arrange(new[]
            {
                new[] { new Run { Text = prepared.Name, Color = Ink, Logo = Logo(prepared.Logo) }, Run.Gray("est prêt.") },
            }, installSteps.FullDisk
                ? "Nothing has been erased yet. Restart to open its installer, which erases the disk when you choose that. Until then, Undo changes removes what hop added."
                : "Enregistrez votre travail, puis redémarrez. Voici ce qui va se passer.", Secondary, steps, installSteps.Notes.Length > 1 ? 24 : 40);
            Footer("Tout annuler", () => ShowUndo(() => _ = ShowReadyAsync()), "Redémarrer", () => _ = RestartIntoInstallerAsync(),
                "Plus tard", Close, Secondary);
            // This screen goes with the restart, just when the steps are needed.
            FooterSecondLink("Copier les étapes", () => CopySteps(prepared.Name, installSteps));
        }

        /// <summary>The steps as plain text, for a phone or a note. The installer partition has them too, in HOP-STEPS.txt.</summary>
        void CopySteps(string name, InstallSteps installSteps)
        {
            int shown = screen;
            var lines = new List<string> { $"Installer {name} avec Pixel Duo", "" };
            for (int i = 0; i < installSteps.Steps.Length; i++) lines.Add($"{i + 1}. {installSteps.Steps[i].Replace("**", "")}");
            if (installSteps.Notes.Length > 0) lines.Add("");
            lines.AddRange(installSteps.Notes.Where(n => !string.IsNullOrEmpty(n)).Select(n => n.Replace("**", "")));
            string said;
            try
            {
                Clipboard.SetText(string.Join(Environment.NewLine, lines));
                said = "Copié.";
            }
            catch { said = "Presse-papiers inaccessible."; }
            if (shown == screen) FooterSecondLink(said, null);
        }

        /// <summary>hop restarted the PC for the installer, and here is Windows again.</summary>
        async Task ShowCameBackAsync()
        {
            int held = HoldScreen();
            InstallSteps help;
            try { help = await engine.GetReturnedHelpAsync(); }
            catch (Exception ex)
            {
                if (ReleaseScreen(held)) ShowBlocked(Describe(ex));
                return;
            }
            if (!ReleaseScreen(held)) return;

            steps.Set(help.Steps, help.Notes);
            Arrange(new[]
            {
                new[] { new Run { Text = prepared.Name, Color = Ink, Logo = Logo(prepared.Logo) }, Run.Gray("n'est pas encore installé.") },
            }, "Vous êtes revenu dans Windows et l'installateur est toujours là. S'il s'était ouvert, cliquez sur Réessayer. Sinon :", Secondary, steps, 32);
            if (help.CanPutFirst)
                Footer("Tout annuler", () => ShowUndo(() => _ = ShowReadyAsync()), "Réessayer", () => _ = RestartIntoInstallerAsync(),
                    "Autre méthode", () => _ = RestartIntoInstallerFirstAsync(), Secondary);
            else
                Footer("Tout annuler", () => ShowUndo(() => _ = ShowReadyAsync()), "Réessayer", () => _ = RestartIntoInstallerAsync(),
                    "Ouvrir le BIOS", () => _ = RestartIntoBiosAsync(), Secondary);
        }

        Task RestartIntoInstallerAsync() => RestartAsync(engine.RestartIntoInstallerAsync,
            $"Vous pouvez aussi redémarrer vous-même, appuyer plusieurs fois sur {startup.BootKey} et choisir l'installateur.");

        Task RestartIntoInstallerFirstAsync() => RestartAsync(engine.RestartIntoInstallerFirstAsync,
            $"Vous pouvez aussi redémarrer vous-même, appuyer plusieurs fois sur {startup.BootKey} et choisir l'installateur.");

        Task RestartToBiosAsync() => RestartAsync(engine.RestartToBiosAsync, "Redémarrez vous-même et appuyez sur Suppr, F2 ou F10 au démarrage.", setsNextStart: false);

        Task RestartIntoBiosAsync() => RestartAsync(engine.RestartIntoFirmwareAsync, "Redémarrez vous-même et appuyez sur Suppr, F2 ou F10 au démarrage.");

        /// <summary>Windows closes hop as it restarts. If that's cancelled, the buttons have to come back.</summary>
        async Task RestartAsync(Func<Task> restart, string doItYourself, bool setsNextStart = true)
        {
            int shown = screen;
            primary.Enabled = secondary.Enabled = footerLink.Enabled = false;
            string problem;
            try
            {
                await restart();
                await Task.Delay(RoomRestartWaitSeconds * 1000);
                problem = "Ce PC n'a pas redémarré. Enregistrez votre travail et réessayez.";
                // What hop set for the next start is still set, whoever restarts the PC next.
                if (setsNextStart) problem += " Le prochain redémarrage ouvrira l'installateur.";
            }
            catch (Exception ex) { problem = Describe(ex); }
            if (shown != screen) return;
            SayAboveSteps(problem + " " + doItYourself, Danger);
            primary.Enabled = secondary.Enabled = footerLink.Enabled = true;
        }

        /// <summary>A longer note than the screen started with mustn't run into the list under it.</summary>
        void SayAboveSteps(string text, Color color)
        {
            note.Set(text, color);
            if (steps.Visible) PlaceSteps(Math.Max(steps.Top, note.Bottom + S(12)));
        }

        // --- Installed -------------------------------------------------------------------------

        /// <summary>Linux went in from the installer, which is now only taking up space.</summary>
        void ShowInstalled()
        {
            Arrange(new[]
            {
                new[] { new Run { Text = prepared.Name, Color = Ink, Logo = Logo(prepared.Logo) }, Run.Gray("est installé.") },
            }, "L'installateur ne sert plus. Retirez-le pour récupérer sa place : Pixel OS et Windows restent. Si vous choisissez Plus tard, rouvrez Pixel Duo pour le retirer.", Secondary, null, 0);
            Footer(null, null, "Retirer l'installateur", () => RemoveChanges(true), "Plus tard", Close);
        }

        /// <summary>A partition can come from an install that failed, and a good install can lose its startup entry, so hop doesn't guess.</summary>
        void ShowUnsure()
        {
            Arrange(new[]
            {
                new[] { new Run { Text = prepared.Name, Color = Ink, Logo = Logo(prepared.Logo) }, Run.Gray("n'est peut-être pas terminé.") },
            }, "Pixel OS est sur le disque, mais pas dans le menu de démarrage. Si l'installation s'est terminée, choisissez Retirer l'installateur. Sinon, tout annuler puis recommencer.", Secondary, null, 0);
            Footer("Tout annuler", () => ShowUndo(ShowUnsure), "Réessayer", () => _ = RestartIntoInstallerAsync(), "Retirer l'installateur", () => RemoveChanges(true), Secondary);
        }

        // --- Undo ----------------------------------------------------------------------------

        void ShowUndo(Action goBack)
        {
            removeAll.Selected = removeInstaller.Selected = false;
            removeAll.Enabled = removeInstaller.Enabled = true;
            Arrange(new[] { new[] { Run.Gray("Retirer"), Run.Black("les changements") } },
                "Choisissez ce qui correspond à ce PC.", Secondary, removeAll, 32);
            Footer("Retour", goBack, "Retirer", null);
        }

        void PickUndo(OptionRow row)
        {
            removeAll.Selected = row == removeAll;
            removeInstaller.Selected = row == removeInstaller;
            bool installerOnly = row == removeInstaller;
            primary.Enabled = true;
            onPrimary = () => RemoveChanges(installerOnly);
        }

        /// <summary>Measures the drive the space came from now and afterwards, because hop forgets which one it was.</summary>
        void RemoveChanges(bool installerOnly) => _ = RemoveChangesAsync(installerOnly);

        async Task RemoveChangesAsync(bool installerOnly)
        {
            string letter = startup.StateLetter, iso = startup.IsoPath;
            // Nothing on this screen can start it a second time while the drive is measured.
            int held = HoldScreen();
            long? before = await engine.GetDriveBytesAsync(letter);
            if (held != screen) return;
            await CleanupAsync(installerOnly, () => _ = ShowRemovedAsync(installerOnly, letter, before, iso));
        }

        /// <summary>Says what actually happened: the drive may have grown, or the space may just be free.</summary>
        async Task ShowRemovedAsync(bool installerOnly, string letter, long? before, string iso)
        {
            long? after = await engine.GetDriveBytesAsync(letter);
            long grew = before != null && after != null ? (after.Value - before.Value) / (1024L * 1024 * 1024) : 0;
            string result = grew > 0 ? $"Le disque {letter}: a récupéré {grew} Go."
                : engine.SpaceNote != null ? engine.SpaceNote
                : installerOnly ? "Sa place est libre, mais Windows ne peut pas la reprendre d'ici."
                : "Sa place est libre sur ce disque.";
            // hop only offers to delete what it downloaded. Someone's own ISO is theirs.
            var downloads = startup.OldDownloads;
            if (downloads != null) result += $" Le fichier téléchargé prend encore {downloads.Amount:0.#} Go.";
            else if (!string.IsNullOrEmpty(iso) && System.IO.File.Exists(iso)) result += $" Votre ISO est toujours ici : {iso}.";
            var title = engine.KeptForLinux ? new[] { Run.Black("Pixel OS est en place.") } : new[] { Run.Black("Changements retirés.") };
            Arrange(new[] { title }, result, Secondary, null, 0);
            if (downloads != null) Footer("Recommencer", ShowChoose, "Supprimer le téléchargement", () => ShowOldDownloads(() => _ = ShowRemovedAsync(installerOnly, letter, before, iso)), "Fermer", Close);
            else Footer("Recommencer", ShowChoose, "Fermer", Close);
        }

        void ShowBlocked(string message)
        {
            Arrange(new[] { new[] { Run.Black("Pixel Duo ne peut pas continuer.") } }, message, Secondary, null, 0);
            if (engine != null) Footer(ReportLink, () => _ = CopyReportAsync(), "Fermer", Close);
            else Footer(null, null, "Fermer", Close);
        }

        const string ReportLink = "Signaler sur GitHub";
        const string NewIssueUrl = "https://github.com/asblPixels/Pixel-OS-/issues/new";

        /// <summary>The PC, the disk layout, the startup menu and the log, ready to paste into an issue. Nothing is sent: the person pastes it, and can read it first.</summary>
        async Task CopyReportAsync()
        {
            int shown = screen;
            footerLink.Set("Copie…", false, Tertiary, false);
            onLink = null;
            string report;
            try
            {
                await StopBackgroundMeasureAsync();
                report = await engine.GetReportAsync();
            }
            catch (Exception ex) { report = Describe(ex); }
            try
            {
                Clipboard.SetText(report);
                bool opened = OpenNewIssue();
                if (shown == screen) footerLink.Set(opened ? "Copié. Collez-le dans la page ouverte." : "Copié. Collez-le dans un ticket GitHub.", false, Tertiary, false);
            }
            catch
            {
                if (shown == screen) footerLink.Set("Presse-papiers inaccessible.", false, Tertiary, false);
            }
        }

        /// <summary>Through Explorer, so the browser doesn't run as administrator like hop.</summary>
        static bool OpenNewIssue()
        {
            try
            {
                string explorer = System.IO.Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), "explorer.exe");
                System.Diagnostics.Process.Start(explorer, NewIssueUrl);
                return true;
            }
            catch (Exception) { return false; }
        }
    }
}
