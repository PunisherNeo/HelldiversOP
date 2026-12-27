

# ---------------------------------------------------------------- instalacao sobre o programa original

ui_original_activation_error = App.activation_error
ui_original_capture_screen = App.capture_screen
ui_original_run_macro = App.run_macro

App.__init__ = app_init
LoadoutOverlay.render = overlay_render
LoadoutOverlay.tick = overlay_tick
App.edit_overlay = lambda self: self.show_page('overlay')
App.edit_actions = lambda self: self.show_page('acoes')
for _f in (
        ui_info, ui_switch, ui_spin, ui_line, ui_fact, ui_ask_name, show_page, ui_wheel,
        ui_styles, ui_header, ui_bottom, ui_build_ops, ui_build_voice, ui_build_overlay, ui_build_actions, ui_build_config,
        ui_fit, ui_ms_changed, ui_compact_changed, ui_auto_confirm, ui_default_interval, ui_interval_all,
        ui_window, ui_track_window, ui_reset_window, ui_states, ui_refresh, ui_tick, add_rearm_row,
        ui_profiles_start, profile_data, profile_dirty, profile_refresh, profile_locked, profile_save, profile_apply,
        profile_pick, profile_new, profile_duplicate, profile_rename, profile_delete, profile_menu,
        ui_overlay_sample, ui_overlay_soon, ui_overlay_preview, ui_overlay_paint, ui_overlay_drag, ui_overlay_place, ui_overlay_changed, ui_overlay_seconds,
        ui_overlay_reset, overlay_changed, toggle_overlay_voice,
        action_used, action_list, action_show, action_changed, action_leave, action_select, action_new, action_warn,
        action_output, action_output_mods, action_output_show, ui_action_clash, action_hot, action_save, action_delete, action_test,
        ui_build_strategies, user_list, user_show, user_note, user_picture, user_values, user_changed, user_leave,
        user_select, user_new, user_arrows, user_ready, user_crop, user_check, user_from_file, user_from_clipboard,
        user_from_screen, user_folder, user_save, user_replace, user_refresh, user_delete,
        ui_shift_changed, run_macro, ui_eagles_equipped, ui_rearm_start, ui_throw_seconds, ui_timers_reset, ui_reset_changed, ui_build_timer_settings,
        ui_read_start, ui_read_step, ui_read_apply, ui_read_sync, ui_read_free, ui_timer_checked, ui_timer_look,
        ui_mute_start, ui_mute_step, ui_mute_visible, ui_mute_toggle, ui_mute_changed, ui_mute_hot, ui_build_mute,
        ui_ready_mark, ui_ready_now, ui_ready_paint, ui_peek_visible,
        ui_timers_start, ui_timer_started, ui_timer_text, ui_timer_tick, ui_timer_step, ui_timer_paint,
        ui_timer_clear, ui_ready_sound, ui_ready_changed, ui_build_ready_sound, ui_cooldown_refresh, ui_cooldown_column, ui_module_effect, ui_build_ship, ui_ship_click, ui_ship_have_changed, ui_ship_refresh, ui_profile_groups,
        ui_play_sound, ui_sound_changed, ui_overlay_layout, ui_update_start, ui_update_schedule, ui_update_auto_changed, ui_update_check, ui_update_wait,
        ui_update_checked, ui_update_refresh, ui_update_button_click, ui_update_offer, ui_update_install, ui_update_launch,
        ui_focus_back, capture_screen, ui_withdraw, ui_show_root, restore_after_capture,
        save, apply_equipped, review_icons, activation_error):
    setattr(App, _f.__name__, _f)
del _f
