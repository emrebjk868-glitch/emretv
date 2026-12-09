import 'package:flutter/material.dart';

Widget _lamp(Widget child, {double r = 32}) {
  return DecoratedBox(
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(r),
      gradient: const LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [Color(0x40FF4A3D), Color(0xFFFF3B30)]),
      boxShadow: const [
        BoxShadow(
            color: Color(0x73E50914), blurRadius: 22, offset: Offset(0, 6))
      ],
    ),
    child: Padding(
      padding: const EdgeInsets.all(1.5),
      child: DecoratedBox(
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(r - 1.5),
          gradient: const LinearGradient(
              begin: Alignment.topCenter,
              end: Alignment.bottomCenter,
              colors: [Color(0xE02A0508), Color(0xE06A0912)]),
        ),
        child: child,
      ),
    ),
  );
}

Widget heroBtn({required VoidCallback onTap}) {
  return Align(
    alignment: Alignment.centerLeft,
    child: _lamp(
      Material(
        color: Colors.transparent,
        child: InkWell(
          borderRadius: BorderRadius.circular(30),
          onTap: onTap,
          child: Padding(
            padding: const EdgeInsets.fromLTRB(8, 8, 20, 8),
            child: Row(mainAxisSize: MainAxisSize.min, children: [
              Container(
                width: 38,
                height: 38,
                decoration: const BoxDecoration(
                    color: Color(0xFFFFE9E7), shape: BoxShape.circle),
                child: const Icon(Icons.play_arrow_rounded,
                    color: Color(0xFFC40012), size: 28),
              ),
              const SizedBox(width: 12),
              const Text('İncele ve izle',
                  style: TextStyle(
                      color: Colors.white,
                      fontSize: 16,
                      fontWeight: FontWeight.w700,
                      letterSpacing: 0.3)),
              const SizedBox(width: 6),
              const Icon(Icons.chevron_right_rounded,
                  color: Colors.white70, size: 22),
            ]),
          ),
        ),
      ),
    ),
  );
}

Widget izleBtn(
    {required VoidCallback? onPressed,
    required Widget label,
    bool full = false}) {
  return Opacity(
    opacity: onPressed == null ? 0.55 : 1,
    child: _lamp(
      FilledButton.icon(
        style: FilledButton.styleFrom(
          backgroundColor: Colors.transparent,
          disabledBackgroundColor: Colors.transparent,
          shadowColor: Colors.transparent,
          foregroundColor: Colors.white,
          disabledForegroundColor: Colors.white70,
          minimumSize: Size(full ? double.infinity : 0, 52),
          shape: const StadiumBorder(),
        ),
        onPressed: onPressed,
        icon: const Icon(Icons.play_arrow_rounded, size: 28),
        label: label,
      ),
    ),
  );
}

Widget fragBtn(
    {required VoidCallback? onPressed,
    required Widget label,
    bool full = false}) {
  return DecoratedBox(
    decoration: BoxDecoration(
      borderRadius: BorderRadius.circular(32),
      color: const Color(0x14FFFFFF),
      boxShadow: const [BoxShadow(color: Color(0x33E50914), blurRadius: 14)],
    ),
    child: OutlinedButton.icon(
      style: OutlinedButton.styleFrom(
        foregroundColor: Colors.white,
        minimumSize: Size(full ? double.infinity : 0, 50),
        shape: const StadiumBorder(),
        side: const BorderSide(color: Color(0x99E50914), width: 1.4),
      ),
      onPressed: onPressed,
      icon: const Icon(Icons.smart_display_rounded, color: Color(0xFFFF4A3D)),
      label: label,
    ),
  );
}
