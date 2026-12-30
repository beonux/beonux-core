/* A keyboard that goes away is announced before it is freed. Otherwise the start picture keeps
 * a pointer to it, and plymouthd crashes when the picture is hidden. */
#include "ply-device-manager.c"

/* No screen is needed here: this takes the place of the library's own function. */
ply_renderer_input_source_t *
ply_renderer_get_input_source (ply_renderer_t *renderer)
{
        return NULL;
}

static ply_keyboard_t *held;
static int told;

static void
on_input (void *user_data, const char *input, size_t size)
{
}

static void
let_go (void *user_data, ply_keyboard_t *keyboard)
{
        assert (keyboard == held);
        ply_keyboard_remove_input_handler (held, (ply_keyboard_input_handler_t) on_input);
        held = NULL;
        told++;
}

int
main (void)
{
        ply_device_manager_t manager = { .keyboard_removed_handler = let_go };
        ply_renderer_t *renderer = (ply_renderer_t *) &manager;

        manager.keyboards = ply_list_new ();
        held = ply_keyboard_new_for_renderer (renderer);
        ply_keyboard_add_input_handler (held, (ply_keyboard_input_handler_t) on_input, NULL);
        ply_list_append_data (manager.keyboards, held);

        free_keyboards_for_renderer (&manager, renderer);

        /* What the start picture does when it is hidden. */
        if (held != NULL)
                ply_keyboard_remove_input_handler (held, (ply_keyboard_input_handler_t) on_input);
        assert (ply_list_get_length (manager.keyboards) == 0);
        if (told != 1) {
                fputs ("The keyboard went away and nobody was told.\n", stderr);
                return 1;
        }
        ply_list_free (manager.keyboards);
        return 0;
}
