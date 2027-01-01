# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'the_ant_farm.ui'
##
## Created by: Qt User Interface Compiler version 6.8.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QAction, QBrush, QColor, QConicalGradient,
    QCursor, QFont, QFontDatabase, QGradient,
    QIcon, QImage, QKeySequence, QLinearGradient,
    QPainter, QPalette, QPixmap, QRadialGradient,
    QTransform)
from PySide6.QtWidgets import (QAbstractItemView, QAbstractScrollArea, QAbstractSpinBox, QApplication,
    QCheckBox, QComboBox, QDoubleSpinBox, QFrame,
    QGridLayout, QGroupBox, QHBoxLayout, QHeaderView,
    QLabel, QLayout, QLineEdit, QMainWindow,
    QMenu, QMenuBar, QProgressBar, QPushButton,
    QRadioButton, QScrollArea, QSizePolicy, QSlider,
    QSpacerItem, QSpinBox, QStackedWidget, QStatusBar,
    QTabWidget, QTableWidget, QTableWidgetItem, QTextEdit,
    QToolButton, QVBoxLayout, QWidget)

from combobox_elide_left import ComboBoxElideLeft
from combobox_filter_enter import ComboBoxFilterEnter
from log_console import LogConsole
from machine_tool_button import MachineToolButton
from qcamera_label import QCameraLabel
from qledlabel import QLedLabel
from saturating_spin_box import SaturatingSpinBox
from vispy_qt_widget import VispyCanvas
import app_resources_rc

class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(1160, 952)
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(MainWindow.sizePolicy().hasHeightForWidth())
        MainWindow.setSizePolicy(sizePolicy)
        MainWindow.setMinimumSize(QSize(1160, 720))
        icon = QIcon()
        icon.addFile(u":/resources/resources/logo/the_ant_farm_logo.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        MainWindow.setWindowIcon(icon)
        MainWindow.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.actionHide_Show_Console = QAction(MainWindow)
        self.actionHide_Show_Console.setObjectName(u"actionHide_Show_Console")
        self.actionHide_Show_Console.setCheckable(True)
        self.actionHide_Show_Console.setChecked(False)
        self.action_console_detach = QAction(MainWindow)
        self.action_console_detach.setObjectName(u"action_console_detach")
        self.action_console_search = QAction(MainWindow)
        self.action_console_search.setObjectName(u"action_console_search")
        self.action_console_zoom_in = QAction(MainWindow)
        self.action_console_zoom_in.setObjectName(u"action_console_zoom_in")
        self.action_console_zoom_out = QAction(MainWindow)
        self.action_console_zoom_out.setObjectName(u"action_console_zoom_out")
        self.action_console_reset_zoom = QAction(MainWindow)
        self.action_console_reset_zoom.setObjectName(u"action_console_reset_zoom")
        self.actionSettings_Preferences = QAction(MainWindow)
        self.actionSettings_Preferences.setObjectName(u"actionSettings_Preferences")
        self.actionSettings_Preferences.setCheckable(True)
        self.actionSettings_Preferences.setChecked(False)
        self.actionSave_Settings = QAction(MainWindow)
        self.actionSave_Settings.setObjectName(u"actionSave_Settings")
        self.action_critical = QAction(MainWindow)
        self.action_critical.setObjectName(u"action_critical")
        self.action_critical.setCheckable(True)
        self.action_error = QAction(MainWindow)
        self.action_error.setObjectName(u"action_error")
        self.action_error.setCheckable(True)
        self.action_warning = QAction(MainWindow)
        self.action_warning.setObjectName(u"action_warning")
        self.action_warning.setCheckable(True)
        self.action_info = QAction(MainWindow)
        self.action_info.setObjectName(u"action_info")
        self.action_info.setCheckable(True)
        self.action_info.setChecked(True)
        self.action_debug = QAction(MainWindow)
        self.action_debug.setObjectName(u"action_debug")
        self.action_debug.setCheckable(True)
        self.actionAbout = QAction(MainWindow)
        self.actionAbout.setObjectName(u"actionAbout")
        self.actionHide_Show_Align_Tab = QAction(MainWindow)
        self.actionHide_Show_Align_Tab.setObjectName(u"actionHide_Show_Align_Tab")
        self.actionHide_Show_Align_Tab.setCheckable(True)
        self.actionDark = QAction(MainWindow)
        self.actionDark.setObjectName(u"actionDark")
        self.actionDark.setCheckable(True)
        self.actionDark.setChecked(True)
        self.actionLight = QAction(MainWindow)
        self.actionLight.setObjectName(u"actionLight")
        self.actionLight.setCheckable(True)
        self.central_widget = QWidget(MainWindow)
        self.central_widget.setObjectName(u"central_widget")
        sizePolicy.setHeightForWidth(self.central_widget.sizePolicy().hasHeightForWidth())
        self.central_widget.setSizePolicy(sizePolicy)
        self.verticalLayout_6 = QVBoxLayout(self.central_widget)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.main_tab_widget = QTabWidget(self.central_widget)
        self.main_tab_widget.setObjectName(u"main_tab_widget")
        font = QFont()
        font.setBold(True)
        self.main_tab_widget.setFont(font)
        self.main_tab_widget.setTabShape(QTabWidget.TabShape.Rounded)
        self.main_tab_widget.setTabsClosable(False)
        self.main_tab_widget.setTabBarAutoHide(False)
        self.view_tab = QWidget()
        self.view_tab.setObjectName(u"view_tab")
        self.view_tab.setFont(font)
        self.horizontalLayout_8 = QHBoxLayout(self.view_tab)
        self.horizontalLayout_8.setObjectName(u"horizontalLayout_8")
        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.prepare_widget = QTabWidget(self.view_tab)
        self.prepare_widget.setObjectName(u"prepare_widget")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.prepare_widget.sizePolicy().hasHeightForWidth())
        self.prepare_widget.setSizePolicy(sizePolicy1)
        self.prepare_widget.setTabPosition(QTabWidget.TabPosition.North)
        self.prepare_widget.setTabShape(QTabWidget.TabShape.Rounded)
        self.load_layers_tab = QWidget()
        self.load_layers_tab.setObjectName(u"load_layers_tab")
        self.verticalLayout_7 = QVBoxLayout(self.load_layers_tab)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.gridLayout = QGridLayout()
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout.setVerticalSpacing(6)
        self.gridLayout.setContentsMargins(1, 1, 1, 1)
        self.no_copper_1_le = QLineEdit(self.load_layers_tab)
        self.no_copper_1_le.setObjectName(u"no_copper_1_le")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.no_copper_1_le.sizePolicy().hasHeightForWidth())
        self.no_copper_1_le.setSizePolicy(sizePolicy2)
        self.no_copper_1_le.setReadOnly(True)

        self.gridLayout.addWidget(self.no_copper_1_le, 5, 0, 1, 1)

        self.no_copper_2_pb = QPushButton(self.load_layers_tab)
        self.no_copper_2_pb.setObjectName(u"no_copper_2_pb")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.no_copper_2_pb.sizePolicy().hasHeightForWidth())
        self.no_copper_2_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.no_copper_2_pb, 6, 1, 1, 1)

        self.no_copper_2_chb = QCheckBox(self.load_layers_tab)
        self.no_copper_2_chb.setObjectName(u"no_copper_2_chb")
        sizePolicy3.setHeightForWidth(self.no_copper_2_chb.sizePolicy().hasHeightForWidth())
        self.no_copper_2_chb.setSizePolicy(sizePolicy3)
        self.no_copper_2_chb.setChecked(True)

        self.gridLayout.addWidget(self.no_copper_2_chb, 6, 2, 1, 1)

        self.profile_file_le = QLineEdit(self.load_layers_tab)
        self.profile_file_le.setObjectName(u"profile_file_le")
        sizePolicy2.setHeightForWidth(self.profile_file_le.sizePolicy().hasHeightForWidth())
        self.profile_file_le.setSizePolicy(sizePolicy2)
        self.profile_file_le.setReadOnly(True)

        self.gridLayout.addWidget(self.profile_file_le, 3, 0, 1, 1)

        self.view_label = QLabel(self.load_layers_tab)
        self.view_label.setObjectName(u"view_label")
        sizePolicy3.setHeightForWidth(self.view_label.sizePolicy().hasHeightForWidth())
        self.view_label.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.view_label, 0, 2, 1, 1)

        self.top_view_chb = QCheckBox(self.load_layers_tab)
        self.top_view_chb.setObjectName(u"top_view_chb")
        sizePolicy3.setHeightForWidth(self.top_view_chb.sizePolicy().hasHeightForWidth())
        self.top_view_chb.setSizePolicy(sizePolicy3)
        self.top_view_chb.setChecked(True)
        self.top_view_chb.setTristate(False)

        self.gridLayout.addWidget(self.top_view_chb, 1, 2, 1, 1)

        self.drill_file_le = QLineEdit(self.load_layers_tab)
        self.drill_file_le.setObjectName(u"drill_file_le")
        sizePolicy2.setHeightForWidth(self.drill_file_le.sizePolicy().hasHeightForWidth())
        self.drill_file_le.setSizePolicy(sizePolicy2)
        self.drill_file_le.setReadOnly(True)

        self.gridLayout.addWidget(self.drill_file_le, 4, 0, 1, 1)

        self.no_copper_1_pb = QPushButton(self.load_layers_tab)
        self.no_copper_1_pb.setObjectName(u"no_copper_1_pb")
        sizePolicy3.setHeightForWidth(self.no_copper_1_pb.sizePolicy().hasHeightForWidth())
        self.no_copper_1_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.no_copper_1_pb, 5, 1, 1, 1)

        self.bottom_view_chb = QCheckBox(self.load_layers_tab)
        self.bottom_view_chb.setObjectName(u"bottom_view_chb")
        sizePolicy3.setHeightForWidth(self.bottom_view_chb.sizePolicy().hasHeightForWidth())
        self.bottom_view_chb.setSizePolicy(sizePolicy3)
        self.bottom_view_chb.setChecked(True)

        self.gridLayout.addWidget(self.bottom_view_chb, 2, 2, 1, 1)

        self.profile_load_pb = QPushButton(self.load_layers_tab)
        self.profile_load_pb.setObjectName(u"profile_load_pb")
        sizePolicy3.setHeightForWidth(self.profile_load_pb.sizePolicy().hasHeightForWidth())
        self.profile_load_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.profile_load_pb, 3, 1, 1, 1)

        self.no_copper_2_le = QLineEdit(self.load_layers_tab)
        self.no_copper_2_le.setObjectName(u"no_copper_2_le")
        sizePolicy2.setHeightForWidth(self.no_copper_2_le.sizePolicy().hasHeightForWidth())
        self.no_copper_2_le.setSizePolicy(sizePolicy2)
        self.no_copper_2_le.setReadOnly(True)

        self.gridLayout.addWidget(self.no_copper_2_le, 6, 0, 1, 1)

        self.no_copper_1_chb = QCheckBox(self.load_layers_tab)
        self.no_copper_1_chb.setObjectName(u"no_copper_1_chb")
        sizePolicy3.setHeightForWidth(self.no_copper_1_chb.sizePolicy().hasHeightForWidth())
        self.no_copper_1_chb.setSizePolicy(sizePolicy3)
        self.no_copper_1_chb.setChecked(True)

        self.gridLayout.addWidget(self.no_copper_1_chb, 5, 2, 1, 1)

        self.clear_views_pb = QPushButton(self.load_layers_tab)
        self.clear_views_pb.setObjectName(u"clear_views_pb")
        sizePolicy3.setHeightForWidth(self.clear_views_pb.sizePolicy().hasHeightForWidth())
        self.clear_views_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.clear_views_pb, 8, 1, 1, 1)

        self.drill_load_pb = QPushButton(self.load_layers_tab)
        self.drill_load_pb.setObjectName(u"drill_load_pb")
        sizePolicy3.setHeightForWidth(self.drill_load_pb.sizePolicy().hasHeightForWidth())
        self.drill_load_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.drill_load_pb, 4, 1, 1, 1)

        self.top_load_pb = QPushButton(self.load_layers_tab)
        self.top_load_pb.setObjectName(u"top_load_pb")
        sizePolicy3.setHeightForWidth(self.top_load_pb.sizePolicy().hasHeightForWidth())
        self.top_load_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.top_load_pb, 1, 1, 1, 1)

        self.bottom_file_le = QLineEdit(self.load_layers_tab)
        self.bottom_file_le.setObjectName(u"bottom_file_le")
        sizePolicy2.setHeightForWidth(self.bottom_file_le.sizePolicy().hasHeightForWidth())
        self.bottom_file_le.setSizePolicy(sizePolicy2)
        self.bottom_file_le.setReadOnly(True)

        self.gridLayout.addWidget(self.bottom_file_le, 2, 0, 1, 1)

        self.bottom_load_pb = QPushButton(self.load_layers_tab)
        self.bottom_load_pb.setObjectName(u"bottom_load_pb")
        sizePolicy3.setHeightForWidth(self.bottom_load_pb.sizePolicy().hasHeightForWidth())
        self.bottom_load_pb.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.bottom_load_pb, 2, 1, 1, 1)

        self.drill_view_chb = QCheckBox(self.load_layers_tab)
        self.drill_view_chb.setObjectName(u"drill_view_chb")
        sizePolicy3.setHeightForWidth(self.drill_view_chb.sizePolicy().hasHeightForWidth())
        self.drill_view_chb.setSizePolicy(sizePolicy3)
        self.drill_view_chb.setChecked(True)

        self.gridLayout.addWidget(self.drill_view_chb, 4, 2, 1, 1)

        self.file_path_l = QLabel(self.load_layers_tab)
        self.file_path_l.setObjectName(u"file_path_l")
        sizePolicy3.setHeightForWidth(self.file_path_l.sizePolicy().hasHeightForWidth())
        self.file_path_l.setSizePolicy(sizePolicy3)

        self.gridLayout.addWidget(self.file_path_l, 0, 0, 1, 1)

        self.top_file_le = QLineEdit(self.load_layers_tab)
        self.top_file_le.setObjectName(u"top_file_le")
        sizePolicy2.setHeightForWidth(self.top_file_le.sizePolicy().hasHeightForWidth())
        self.top_file_le.setSizePolicy(sizePolicy2)
        self.top_file_le.setReadOnly(True)

        self.gridLayout.addWidget(self.top_file_le, 1, 0, 1, 1)

        self.all_view_chb = QCheckBox(self.load_layers_tab)
        self.all_view_chb.setObjectName(u"all_view_chb")
        sizePolicy3.setHeightForWidth(self.all_view_chb.sizePolicy().hasHeightForWidth())
        self.all_view_chb.setSizePolicy(sizePolicy3)
        self.all_view_chb.setChecked(True)

        self.gridLayout.addWidget(self.all_view_chb, 8, 2, 1, 1)

        self.profile_view_chb = QCheckBox(self.load_layers_tab)
        self.profile_view_chb.setObjectName(u"profile_view_chb")
        sizePolicy3.setHeightForWidth(self.profile_view_chb.sizePolicy().hasHeightForWidth())
        self.profile_view_chb.setSizePolicy(sizePolicy3)
        self.profile_view_chb.setChecked(True)

        self.gridLayout.addWidget(self.profile_view_chb, 3, 2, 1, 1)

        self.horizontal_spacer = QSpacerItem(140, 17, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout.addItem(self.horizontal_spacer, 8, 0, 1, 1)

        self.horizontal_spacer_2 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.horizontal_spacer_2, 7, 0, 1, 1)


        self.verticalLayout_7.addLayout(self.gridLayout)

        self.verticalSpacer = QSpacerItem(20, 400, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_7.addItem(self.verticalSpacer)

        self.prepare_widget.addTab(self.load_layers_tab, "")
        self.create_job_tab = QWidget()
        self.create_job_tab.setObjectName(u"create_job_tab")
        self.verticalLayout_8 = QVBoxLayout(self.create_job_tab)
        self.verticalLayout_8.setObjectName(u"verticalLayout_8")
        self.layer_choice_cb = QComboBox(self.create_job_tab)
        self.layer_choice_cb.setObjectName(u"layer_choice_cb")

        self.verticalLayout_8.addWidget(self.layer_choice_cb)

        self.jobs_sw = QStackedWidget(self.create_job_tab)
        self.jobs_sw.setObjectName(u"jobs_sw")
        self.empty_page = QWidget()
        self.empty_page.setObjectName(u"empty_page")
        self.gridLayout_8 = QGridLayout(self.empty_page)
        self.gridLayout_8.setObjectName(u"gridLayout_8")
        self.label = QLabel(self.empty_page)
        self.label.setObjectName(u"label")

        self.gridLayout_8.addWidget(self.label, 0, 0, 1, 1)

        self.jobs_sw.addWidget(self.empty_page)
        self.top_page = QWidget()
        self.top_page.setObjectName(u"top_page")
        self.gridLayout_2 = QGridLayout(self.top_page)
        self.gridLayout_2.setObjectName(u"gridLayout_2")
        self.top_cut_z_dsb = QDoubleSpinBox(self.top_page)
        self.top_cut_z_dsb.setObjectName(u"top_cut_z_dsb")
        self.top_cut_z_dsb.setAccelerated(True)
        self.top_cut_z_dsb.setDecimals(4)
        self.top_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.top_cut_z_dsb.setMaximum(9999.000000000000000)
        self.top_cut_z_dsb.setSingleStep(0.000100000000000)
        self.top_cut_z_dsb.setValue(0.000000000000000)

        self.gridLayout_2.addWidget(self.top_cut_z_dsb, 3, 1, 1, 1)

        self.top_tool_diameter_la = QLabel(self.top_page)
        self.top_tool_diameter_la.setObjectName(u"top_tool_diameter_la")

        self.gridLayout_2.addWidget(self.top_tool_diameter_la, 0, 0, 1, 1)

        self.top_generate_job_pb = QPushButton(self.top_page)
        self.top_generate_job_pb.setObjectName(u"top_generate_job_pb")

        self.gridLayout_2.addWidget(self.top_generate_job_pb, 11, 0, 1, 2)

        self.top_n_passes_la = QLabel(self.top_page)
        self.top_n_passes_la.setObjectName(u"top_n_passes_la")

        self.gridLayout_2.addWidget(self.top_n_passes_la, 1, 0, 1, 1)

        self.top_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_2.addItem(self.top_vertical_spacer, 10, 0, 1, 2)

        self.top_travel_z_la = QLabel(self.top_page)
        self.top_travel_z_la.setObjectName(u"top_travel_z_la")

        self.gridLayout_2.addWidget(self.top_travel_z_la, 4, 0, 1, 1)

        self.top_travel_z_dsb = QDoubleSpinBox(self.top_page)
        self.top_travel_z_dsb.setObjectName(u"top_travel_z_dsb")
        self.top_travel_z_dsb.setAccelerated(True)
        self.top_travel_z_dsb.setDecimals(2)
        self.top_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.top_travel_z_dsb.setMaximum(9999.000000000000000)
        self.top_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_2.addWidget(self.top_travel_z_dsb, 4, 1, 1, 1)

        self.top_cut_z_la = QLabel(self.top_page)
        self.top_cut_z_la.setObjectName(u"top_cut_z_la")

        self.gridLayout_2.addWidget(self.top_cut_z_la, 3, 0, 1, 1)

        self.top_overlap_la = QLabel(self.top_page)
        self.top_overlap_la.setObjectName(u"top_overlap_la")

        self.gridLayout_2.addWidget(self.top_overlap_la, 2, 0, 1, 1)

        self.top_spindle_speed_la = QLabel(self.top_page)
        self.top_spindle_speed_la.setObjectName(u"top_spindle_speed_la")

        self.gridLayout_2.addWidget(self.top_spindle_speed_la, 6, 0, 1, 1)

        self.top_xy_feed_rate_dsb = QDoubleSpinBox(self.top_page)
        self.top_xy_feed_rate_dsb.setObjectName(u"top_xy_feed_rate_dsb")
        self.top_xy_feed_rate_dsb.setAccelerated(True)
        self.top_xy_feed_rate_dsb.setDecimals(2)
        self.top_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.top_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_2.addWidget(self.top_xy_feed_rate_dsb, 7, 1, 1, 1)

        self.top_tool_diameter_dsb = QDoubleSpinBox(self.top_page)
        self.top_tool_diameter_dsb.setObjectName(u"top_tool_diameter_dsb")
        self.top_tool_diameter_dsb.setAccelerated(True)
        self.top_tool_diameter_dsb.setDecimals(4)
        self.top_tool_diameter_dsb.setMinimum(0.000100000000000)
        self.top_tool_diameter_dsb.setMaximum(100.000000000000000)
        self.top_tool_diameter_dsb.setSingleStep(0.000100000000000)
        self.top_tool_diameter_dsb.setStepType(QAbstractSpinBox.StepType.DefaultStepType)

        self.gridLayout_2.addWidget(self.top_tool_diameter_dsb, 0, 1, 1, 1)

        self.top_xy_feed_rate_la = QLabel(self.top_page)
        self.top_xy_feed_rate_la.setObjectName(u"top_xy_feed_rate_la")

        self.gridLayout_2.addWidget(self.top_xy_feed_rate_la, 7, 0, 1, 1)

        self.top_n_passes_sb = QSpinBox(self.top_page)
        self.top_n_passes_sb.setObjectName(u"top_n_passes_sb")
        self.top_n_passes_sb.setMinimum(1)

        self.gridLayout_2.addWidget(self.top_n_passes_sb, 1, 1, 1, 1)

        self.top_spindle_speed_dsb = QDoubleSpinBox(self.top_page)
        self.top_spindle_speed_dsb.setObjectName(u"top_spindle_speed_dsb")
        self.top_spindle_speed_dsb.setDecimals(2)
        self.top_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.top_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_2.addWidget(self.top_spindle_speed_dsb, 6, 1, 1, 1)

        self.top_overlap_dsb = QDoubleSpinBox(self.top_page)
        self.top_overlap_dsb.setObjectName(u"top_overlap_dsb")
        self.top_overlap_dsb.setAccelerated(True)
        self.top_overlap_dsb.setDecimals(2)
        self.top_overlap_dsb.setMinimum(0.000000000000000)
        self.top_overlap_dsb.setMaximum(1.000000000000000)
        self.top_overlap_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_2.addWidget(self.top_overlap_dsb, 2, 1, 1, 1)

        self.top_z_feed_rate_la = QLabel(self.top_page)
        self.top_z_feed_rate_la.setObjectName(u"top_z_feed_rate_la")

        self.gridLayout_2.addWidget(self.top_z_feed_rate_la, 9, 0, 1, 1)

        self.top_z_feed_rate_dsb = QDoubleSpinBox(self.top_page)
        self.top_z_feed_rate_dsb.setObjectName(u"top_z_feed_rate_dsb")
        self.top_z_feed_rate_dsb.setAccelerated(True)
        self.top_z_feed_rate_dsb.setDecimals(2)
        self.top_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.top_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_2.addWidget(self.top_z_feed_rate_dsb, 9, 1, 1, 1)

        self.jobs_sw.addWidget(self.top_page)
        self.bottom_page = QWidget()
        self.bottom_page.setObjectName(u"bottom_page")
        self.gridLayout_3 = QGridLayout(self.bottom_page)
        self.gridLayout_3.setObjectName(u"gridLayout_3")
        self.bottom_z_feed_rate_la = QLabel(self.bottom_page)
        self.bottom_z_feed_rate_la.setObjectName(u"bottom_z_feed_rate_la")

        self.gridLayout_3.addWidget(self.bottom_z_feed_rate_la, 9, 0, 1, 1)

        self.bottom_cut_z_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_cut_z_dsb.setObjectName(u"bottom_cut_z_dsb")
        self.bottom_cut_z_dsb.setAccelerated(True)
        self.bottom_cut_z_dsb.setDecimals(4)
        self.bottom_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.bottom_cut_z_dsb.setMaximum(9999.000000000000000)
        self.bottom_cut_z_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_3.addWidget(self.bottom_cut_z_dsb, 4, 1, 1, 1)

        self.bottom_z_feed_rate_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_z_feed_rate_dsb.setObjectName(u"bottom_z_feed_rate_dsb")
        self.bottom_z_feed_rate_dsb.setAccelerated(True)
        self.bottom_z_feed_rate_dsb.setDecimals(2)
        self.bottom_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.bottom_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_3.addWidget(self.bottom_z_feed_rate_dsb, 9, 1, 1, 1)

        self.bottom_tool_diameter_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_tool_diameter_dsb.setObjectName(u"bottom_tool_diameter_dsb")
        self.bottom_tool_diameter_dsb.setAccelerated(True)
        self.bottom_tool_diameter_dsb.setDecimals(4)
        self.bottom_tool_diameter_dsb.setMinimum(0.010000000000000)
        self.bottom_tool_diameter_dsb.setMaximum(100.000000000000000)
        self.bottom_tool_diameter_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_3.addWidget(self.bottom_tool_diameter_dsb, 1, 1, 1, 1)

        self.bottom_n_passes_sb = QSpinBox(self.bottom_page)
        self.bottom_n_passes_sb.setObjectName(u"bottom_n_passes_sb")
        self.bottom_n_passes_sb.setMinimum(1)

        self.gridLayout_3.addWidget(self.bottom_n_passes_sb, 2, 1, 1, 1)

        self.bottom_overlap_la = QLabel(self.bottom_page)
        self.bottom_overlap_la.setObjectName(u"bottom_overlap_la")

        self.gridLayout_3.addWidget(self.bottom_overlap_la, 3, 0, 1, 1)

        self.bottom_generate_job_pb = QPushButton(self.bottom_page)
        self.bottom_generate_job_pb.setObjectName(u"bottom_generate_job_pb")

        self.gridLayout_3.addWidget(self.bottom_generate_job_pb, 12, 0, 1, 2)

        self.bottom_xy_feed_rate_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_xy_feed_rate_dsb.setObjectName(u"bottom_xy_feed_rate_dsb")
        self.bottom_xy_feed_rate_dsb.setAccelerated(True)
        self.bottom_xy_feed_rate_dsb.setDecimals(2)
        self.bottom_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.bottom_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_3.addWidget(self.bottom_xy_feed_rate_dsb, 8, 1, 1, 1)

        self.bottom_overlap_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_overlap_dsb.setObjectName(u"bottom_overlap_dsb")
        self.bottom_overlap_dsb.setDecimals(2)
        self.bottom_overlap_dsb.setMinimum(0.000000000000000)
        self.bottom_overlap_dsb.setMaximum(1.000000000000000)
        self.bottom_overlap_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_3.addWidget(self.bottom_overlap_dsb, 3, 1, 1, 1)

        self.bottom_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_3.addItem(self.bottom_vertical_spacer, 11, 0, 1, 2)

        self.bottom_tool_diameter_la = QLabel(self.bottom_page)
        self.bottom_tool_diameter_la.setObjectName(u"bottom_tool_diameter_la")

        self.gridLayout_3.addWidget(self.bottom_tool_diameter_la, 1, 0, 1, 1)

        self.bottom_n_passes_la = QLabel(self.bottom_page)
        self.bottom_n_passes_la.setObjectName(u"bottom_n_passes_la")

        self.gridLayout_3.addWidget(self.bottom_n_passes_la, 2, 0, 1, 1)

        self.bottom_travel_z_la = QLabel(self.bottom_page)
        self.bottom_travel_z_la.setObjectName(u"bottom_travel_z_la")

        self.gridLayout_3.addWidget(self.bottom_travel_z_la, 5, 0, 1, 1)

        self.bottom_cut_z_la = QLabel(self.bottom_page)
        self.bottom_cut_z_la.setObjectName(u"bottom_cut_z_la")

        self.gridLayout_3.addWidget(self.bottom_cut_z_la, 4, 0, 1, 1)

        self.bottom_travel_z_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_travel_z_dsb.setObjectName(u"bottom_travel_z_dsb")
        self.bottom_travel_z_dsb.setAccelerated(True)
        self.bottom_travel_z_dsb.setDecimals(2)
        self.bottom_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.bottom_travel_z_dsb.setMaximum(9999.000000000000000)
        self.bottom_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_3.addWidget(self.bottom_travel_z_dsb, 5, 1, 1, 1)

        self.bottom_xy_feed_rate_la = QLabel(self.bottom_page)
        self.bottom_xy_feed_rate_la.setObjectName(u"bottom_xy_feed_rate_la")

        self.gridLayout_3.addWidget(self.bottom_xy_feed_rate_la, 8, 0, 1, 1)

        self.bottom_spindle_speed_la = QLabel(self.bottom_page)
        self.bottom_spindle_speed_la.setObjectName(u"bottom_spindle_speed_la")

        self.gridLayout_3.addWidget(self.bottom_spindle_speed_la, 6, 0, 1, 1)

        self.bottom_spindle_speed_dsb = QDoubleSpinBox(self.bottom_page)
        self.bottom_spindle_speed_dsb.setObjectName(u"bottom_spindle_speed_dsb")
        self.bottom_spindle_speed_dsb.setAccelerated(True)
        self.bottom_spindle_speed_dsb.setDecimals(2)
        self.bottom_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.bottom_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_3.addWidget(self.bottom_spindle_speed_dsb, 6, 1, 1, 1)

        self.jobs_sw.addWidget(self.bottom_page)
        self.profile_page = QWidget()
        self.profile_page.setObjectName(u"profile_page")
        self.gridLayout_4 = QGridLayout(self.profile_page)
        self.gridLayout_4.setObjectName(u"gridLayout_4")
        self.profile_depth_pass_la = QLabel(self.profile_page)
        self.profile_depth_pass_la.setObjectName(u"profile_depth_pass_la")

        self.gridLayout_4.addWidget(self.profile_depth_pass_la, 3, 1, 1, 1)

        self.profile_xy_feed_rate_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_xy_feed_rate_dsb.setObjectName(u"profile_xy_feed_rate_dsb")
        self.profile_xy_feed_rate_dsb.setDecimals(2)
        self.profile_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.profile_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_4.addWidget(self.profile_xy_feed_rate_dsb, 9, 3, 1, 1)

        self.profile_cut_z_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_cut_z_dsb.setObjectName(u"profile_cut_z_dsb")
        self.profile_cut_z_dsb.setAccelerated(True)
        self.profile_cut_z_dsb.setDecimals(4)
        self.profile_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.profile_cut_z_dsb.setMaximum(9999.000000000000000)
        self.profile_cut_z_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_4.addWidget(self.profile_cut_z_dsb, 5, 3, 1, 1)

        self.profile_margin_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_margin_dsb.setObjectName(u"profile_margin_dsb")
        self.profile_margin_dsb.setDecimals(2)
        self.profile_margin_dsb.setMinimum(0.000000000000000)
        self.profile_margin_dsb.setMaximum(9999.000000000000000)
        self.profile_margin_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_4.addWidget(self.profile_margin_dsb, 1, 3, 1, 1)

        self.profile_depth_pass_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_depth_pass_dsb.setObjectName(u"profile_depth_pass_dsb")
        self.profile_depth_pass_dsb.setAccelerated(True)
        self.profile_depth_pass_dsb.setDecimals(2)
        self.profile_depth_pass_dsb.setMinimum(0.000000000000000)
        self.profile_depth_pass_dsb.setMaximum(9999.000000000000000)
        self.profile_depth_pass_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_4.addWidget(self.profile_depth_pass_dsb, 3, 3, 1, 1)

        self.profile_taps_layout_la = QLabel(self.profile_page)
        self.profile_taps_layout_la.setObjectName(u"profile_taps_layout_la")

        self.gridLayout_4.addWidget(self.profile_taps_layout_la, 11, 1, 1, 1)

        self.profile_margin_la = QLabel(self.profile_page)
        self.profile_margin_la.setObjectName(u"profile_margin_la")

        self.gridLayout_4.addWidget(self.profile_margin_la, 1, 1, 1, 1)

        self.profile_tap_size_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_tap_size_dsb.setObjectName(u"profile_tap_size_dsb")
        self.profile_tap_size_dsb.setAccelerated(True)
        self.profile_tap_size_dsb.setDecimals(2)
        self.profile_tap_size_dsb.setMinimum(-9999.000000000000000)
        self.profile_tap_size_dsb.setMaximum(9999.000000000000000)
        self.profile_tap_size_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_4.addWidget(self.profile_tap_size_dsb, 12, 3, 1, 1)

        self.profile_cut_z_la = QLabel(self.profile_page)
        self.profile_cut_z_la.setObjectName(u"profile_cut_z_la")

        self.gridLayout_4.addWidget(self.profile_cut_z_la, 5, 1, 1, 1)

        self.profile_xy_feed_rate_la = QLabel(self.profile_page)
        self.profile_xy_feed_rate_la.setObjectName(u"profile_xy_feed_rate_la")

        self.gridLayout_4.addWidget(self.profile_xy_feed_rate_la, 9, 1, 1, 1)

        self.profile_z_feed_rate_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_z_feed_rate_dsb.setObjectName(u"profile_z_feed_rate_dsb")
        self.profile_z_feed_rate_dsb.setDecimals(2)
        self.profile_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.profile_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_4.addWidget(self.profile_z_feed_rate_dsb, 10, 3, 1, 1)

        self.profile_generate_job_pb = QPushButton(self.profile_page)
        self.profile_generate_job_pb.setObjectName(u"profile_generate_job_pb")

        self.gridLayout_4.addWidget(self.profile_generate_job_pb, 16, 1, 1, 3)

        self.profile_tool_diameter_la = QLabel(self.profile_page)
        self.profile_tool_diameter_la.setObjectName(u"profile_tool_diameter_la")

        self.gridLayout_4.addWidget(self.profile_tool_diameter_la, 0, 1, 1, 1)

        self.profile_multi_depth_chb = QCheckBox(self.profile_page)
        self.profile_multi_depth_chb.setObjectName(u"profile_multi_depth_chb")
        sizePolicy2.setHeightForWidth(self.profile_multi_depth_chb.sizePolicy().hasHeightForWidth())
        self.profile_multi_depth_chb.setSizePolicy(sizePolicy2)
        self.profile_multi_depth_chb.setMinimumSize(QSize(123, 0))

        self.gridLayout_4.addWidget(self.profile_multi_depth_chb, 2, 3, 1, 1)

        self.profile_z_feed_rate_la = QLabel(self.profile_page)
        self.profile_z_feed_rate_la.setObjectName(u"profile_z_feed_rate_la")

        self.gridLayout_4.addWidget(self.profile_z_feed_rate_la, 10, 1, 1, 1)

        self.profile_tool_diameter_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_tool_diameter_dsb.setObjectName(u"profile_tool_diameter_dsb")
        self.profile_tool_diameter_dsb.setAccelerated(True)
        self.profile_tool_diameter_dsb.setDecimals(4)
        self.profile_tool_diameter_dsb.setMinimum(0.000100000000000)
        self.profile_tool_diameter_dsb.setMaximum(100.000000000000000)
        self.profile_tool_diameter_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_4.addWidget(self.profile_tool_diameter_dsb, 0, 3, 1, 1)

        self.profile_tap_size_la = QLabel(self.profile_page)
        self.profile_tap_size_la.setObjectName(u"profile_tap_size_la")

        self.gridLayout_4.addWidget(self.profile_tap_size_la, 12, 1, 1, 1)

        self.profile_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_4.addItem(self.profile_vertical_spacer, 15, 1, 1, 3)

        self.profile_travel_z_la = QLabel(self.profile_page)
        self.profile_travel_z_la.setObjectName(u"profile_travel_z_la")

        self.gridLayout_4.addWidget(self.profile_travel_z_la, 6, 1, 1, 1)

        self.profile_travel_z_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_travel_z_dsb.setObjectName(u"profile_travel_z_dsb")
        self.profile_travel_z_dsb.setAccelerated(True)
        self.profile_travel_z_dsb.setDecimals(2)
        self.profile_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.profile_travel_z_dsb.setMaximum(9999.000000000000000)
        self.profile_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_4.addWidget(self.profile_travel_z_dsb, 6, 3, 1, 1)

        self.profile_taps_layout_cb = QComboBox(self.profile_page)
        self.profile_taps_layout_cb.setObjectName(u"profile_taps_layout_cb")

        self.gridLayout_4.addWidget(self.profile_taps_layout_cb, 11, 3, 1, 1)

        self.profile_multi_depth_la = QLabel(self.profile_page)
        self.profile_multi_depth_la.setObjectName(u"profile_multi_depth_la")

        self.gridLayout_4.addWidget(self.profile_multi_depth_la, 2, 1, 1, 1)

        self.profile_spindle_speed_la = QLabel(self.profile_page)
        self.profile_spindle_speed_la.setObjectName(u"profile_spindle_speed_la")

        self.gridLayout_4.addWidget(self.profile_spindle_speed_la, 7, 1, 1, 1)

        self.profile_spindle_speed_dsb = QDoubleSpinBox(self.profile_page)
        self.profile_spindle_speed_dsb.setObjectName(u"profile_spindle_speed_dsb")
        self.profile_spindle_speed_dsb.setAccelerated(True)
        self.profile_spindle_speed_dsb.setDecimals(2)
        self.profile_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.profile_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_4.addWidget(self.profile_spindle_speed_dsb, 7, 3, 1, 1)

        self.profile_mirror_la = QLabel(self.profile_page)
        self.profile_mirror_la.setObjectName(u"profile_mirror_la")

        self.gridLayout_4.addWidget(self.profile_mirror_la, 13, 1, 1, 1)

        self.profile_mirror_chb = QCheckBox(self.profile_page)
        self.profile_mirror_chb.setObjectName(u"profile_mirror_chb")
        sizePolicy2.setHeightForWidth(self.profile_mirror_chb.sizePolicy().hasHeightForWidth())
        self.profile_mirror_chb.setSizePolicy(sizePolicy2)
        self.profile_mirror_chb.setMinimumSize(QSize(123, 0))

        self.gridLayout_4.addWidget(self.profile_mirror_chb, 13, 3, 1, 1)

        self.jobs_sw.addWidget(self.profile_page)
        self.drill_page = QWidget()
        self.drill_page.setObjectName(u"drill_page")
        self.gridLayout_5 = QGridLayout(self.drill_page)
        self.gridLayout_5.setObjectName(u"gridLayout_5")
        self.drill_milling_tool_diameter_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_milling_tool_diameter_dsb.setObjectName(u"drill_milling_tool_diameter_dsb")
        self.drill_milling_tool_diameter_dsb.setAccelerated(True)
        self.drill_milling_tool_diameter_dsb.setDecimals(4)
        self.drill_milling_tool_diameter_dsb.setMinimum(0.010000000000000)
        self.drill_milling_tool_diameter_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_5.addWidget(self.drill_milling_tool_diameter_dsb, 4, 2, 1, 1)

        self.drill_travel_z_la = QLabel(self.drill_page)
        self.drill_travel_z_la.setObjectName(u"drill_travel_z_la")

        self.gridLayout_5.addWidget(self.drill_travel_z_la, 7, 1, 1, 1)

        self.add_drill_tool_tb = QToolButton(self.drill_page)
        self.add_drill_tool_tb.setObjectName(u"add_drill_tool_tb")

        self.gridLayout_5.addWidget(self.add_drill_tool_tb, 2, 1, 1, 1)

        self.drill_z_feed_rate_la = QLabel(self.drill_page)
        self.drill_z_feed_rate_la.setObjectName(u"drill_z_feed_rate_la")

        self.gridLayout_5.addWidget(self.drill_z_feed_rate_la, 12, 1, 1, 1)

        self.drill_xy_feed_rate_la = QLabel(self.drill_page)
        self.drill_xy_feed_rate_la.setObjectName(u"drill_xy_feed_rate_la")

        self.gridLayout_5.addWidget(self.drill_xy_feed_rate_la, 10, 1, 1, 1)

        self.drill_cut_z_la = QLabel(self.drill_page)
        self.drill_cut_z_la.setObjectName(u"drill_cut_z_la")

        self.gridLayout_5.addWidget(self.drill_cut_z_la, 6, 1, 1, 1)

        self.drill_travel_z_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_travel_z_dsb.setObjectName(u"drill_travel_z_dsb")
        self.drill_travel_z_dsb.setAccelerated(True)
        self.drill_travel_z_dsb.setDecimals(2)
        self.drill_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.drill_travel_z_dsb.setMaximum(9999.000000000000000)
        self.drill_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_5.addWidget(self.drill_travel_z_dsb, 7, 2, 1, 1)

        self.drill_milling_tool_la = QLabel(self.drill_page)
        self.drill_milling_tool_la.setObjectName(u"drill_milling_tool_la")

        self.gridLayout_5.addWidget(self.drill_milling_tool_la, 3, 1, 1, 1)

        self.remove_drill_tool_tb = QToolButton(self.drill_page)
        self.remove_drill_tool_tb.setObjectName(u"remove_drill_tool_tb")

        self.gridLayout_5.addWidget(self.remove_drill_tool_tb, 2, 2, 1, 1)

        self.drill_milling_tool_chb = QCheckBox(self.drill_page)
        self.drill_milling_tool_chb.setObjectName(u"drill_milling_tool_chb")

        self.gridLayout_5.addWidget(self.drill_milling_tool_chb, 3, 2, 1, 1)

        self.drill_optimization_la = QLabel(self.drill_page)
        self.drill_optimization_la.setObjectName(u"drill_optimization_la")

        self.gridLayout_5.addWidget(self.drill_optimization_la, 13, 1, 1, 1)

        self.drill_z_feed_rate_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_z_feed_rate_dsb.setObjectName(u"drill_z_feed_rate_dsb")
        self.drill_z_feed_rate_dsb.setAccelerated(True)
        self.drill_z_feed_rate_dsb.setDecimals(2)
        self.drill_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.drill_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_5.addWidget(self.drill_z_feed_rate_dsb, 12, 2, 1, 1)

        self.drill_tw = QTableWidget(self.drill_page)
        if (self.drill_tw.columnCount() < 2):
            self.drill_tw.setColumnCount(2)
        __qtablewidgetitem = QTableWidgetItem()
        self.drill_tw.setHorizontalHeaderItem(0, __qtablewidgetitem)
        __qtablewidgetitem1 = QTableWidgetItem()
        self.drill_tw.setHorizontalHeaderItem(1, __qtablewidgetitem1)
        self.drill_tw.setObjectName(u"drill_tw")
        self.drill_tw.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.drill_tw.setColumnCount(2)

        self.gridLayout_5.addWidget(self.drill_tw, 0, 1, 1, 2)

        self.drill_cut_z_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_cut_z_dsb.setObjectName(u"drill_cut_z_dsb")
        self.drill_cut_z_dsb.setDecimals(4)
        self.drill_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.drill_cut_z_dsb.setMaximum(9999.000000000000000)
        self.drill_cut_z_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_5.addWidget(self.drill_cut_z_dsb, 6, 2, 1, 1)

        self.drill_spindle_speed_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_spindle_speed_dsb.setObjectName(u"drill_spindle_speed_dsb")
        self.drill_spindle_speed_dsb.setAccelerated(True)
        self.drill_spindle_speed_dsb.setDecimals(2)
        self.drill_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.drill_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_5.addWidget(self.drill_spindle_speed_dsb, 8, 2, 1, 1)

        self.drill_spindle_speed_la = QLabel(self.drill_page)
        self.drill_spindle_speed_la.setObjectName(u"drill_spindle_speed_la")

        self.gridLayout_5.addWidget(self.drill_spindle_speed_la, 8, 1, 1, 1)

        self.drill_xy_feed_rate_dsb = QDoubleSpinBox(self.drill_page)
        self.drill_xy_feed_rate_dsb.setObjectName(u"drill_xy_feed_rate_dsb")
        self.drill_xy_feed_rate_dsb.setAccelerated(True)
        self.drill_xy_feed_rate_dsb.setDecimals(2)
        self.drill_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.drill_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_5.addWidget(self.drill_xy_feed_rate_dsb, 10, 2, 1, 1)

        self.drill_milling_tool_diameter_la = QLabel(self.drill_page)
        self.drill_milling_tool_diameter_la.setObjectName(u"drill_milling_tool_diameter_la")

        self.gridLayout_5.addWidget(self.drill_milling_tool_diameter_la, 4, 1, 1, 1)

        self.drill_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_5.addItem(self.drill_vertical_spacer, 15, 1, 1, 2)

        self.drill_generate_job_pb = QPushButton(self.drill_page)
        self.drill_generate_job_pb.setObjectName(u"drill_generate_job_pb")

        self.gridLayout_5.addWidget(self.drill_generate_job_pb, 16, 1, 1, 2)

        self.drill_mirror_la = QLabel(self.drill_page)
        self.drill_mirror_la.setObjectName(u"drill_mirror_la")

        self.gridLayout_5.addWidget(self.drill_mirror_la, 14, 1, 1, 1)

        self.drill_mirror_chb = QCheckBox(self.drill_page)
        self.drill_mirror_chb.setObjectName(u"drill_mirror_chb")
        sizePolicy2.setHeightForWidth(self.drill_mirror_chb.sizePolicy().hasHeightForWidth())
        self.drill_mirror_chb.setSizePolicy(sizePolicy2)
        self.drill_mirror_chb.setMinimumSize(QSize(123, 0))

        self.gridLayout_5.addWidget(self.drill_mirror_chb, 14, 2, 1, 1)

        self.drill_algo_choice_cb = QComboBox(self.drill_page)
        self.drill_algo_choice_cb.addItem("")
        self.drill_algo_choice_cb.addItem("")
        self.drill_algo_choice_cb.addItem("")
        self.drill_algo_choice_cb.setObjectName(u"drill_algo_choice_cb")

        self.gridLayout_5.addWidget(self.drill_algo_choice_cb, 13, 2, 1, 1)

        self.jobs_sw.addWidget(self.drill_page)
        self.nc_area_top_page = QWidget()
        self.nc_area_top_page.setObjectName(u"nc_area_top_page")
        self.gridLayout_6 = QGridLayout(self.nc_area_top_page)
        self.gridLayout_6.setObjectName(u"gridLayout_6")
        self.nc_top_overlap_la = QLabel(self.nc_area_top_page)
        self.nc_top_overlap_la.setObjectName(u"nc_top_overlap_la")

        self.gridLayout_6.addWidget(self.nc_top_overlap_la, 1, 0, 1, 1)

        self.nc_top_cut_z_la = QLabel(self.nc_area_top_page)
        self.nc_top_cut_z_la.setObjectName(u"nc_top_cut_z_la")

        self.gridLayout_6.addWidget(self.nc_top_cut_z_la, 2, 0, 1, 1)

        self.nc_top_xy_feed_rate_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_xy_feed_rate_dsb.setObjectName(u"nc_top_xy_feed_rate_dsb")
        self.nc_top_xy_feed_rate_dsb.setAccelerated(True)
        self.nc_top_xy_feed_rate_dsb.setDecimals(2)
        self.nc_top_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.nc_top_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_6.addWidget(self.nc_top_xy_feed_rate_dsb, 5, 1, 1, 1)

        self.nc_top_travel_z_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_travel_z_dsb.setObjectName(u"nc_top_travel_z_dsb")
        self.nc_top_travel_z_dsb.setAccelerated(True)
        self.nc_top_travel_z_dsb.setDecimals(2)
        self.nc_top_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.nc_top_travel_z_dsb.setMaximum(9999.000000000000000)
        self.nc_top_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_6.addWidget(self.nc_top_travel_z_dsb, 3, 1, 1, 1)

        self.nc_top_spindle_speed_la = QLabel(self.nc_area_top_page)
        self.nc_top_spindle_speed_la.setObjectName(u"nc_top_spindle_speed_la")

        self.gridLayout_6.addWidget(self.nc_top_spindle_speed_la, 4, 0, 1, 1)

        self.nc_top_tool_diameter_la = QLabel(self.nc_area_top_page)
        self.nc_top_tool_diameter_la.setObjectName(u"nc_top_tool_diameter_la")

        self.gridLayout_6.addWidget(self.nc_top_tool_diameter_la, 0, 0, 1, 1)

        self.nc_top_cut_z_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_cut_z_dsb.setObjectName(u"nc_top_cut_z_dsb")
        self.nc_top_cut_z_dsb.setAccelerated(True)
        self.nc_top_cut_z_dsb.setDecimals(4)
        self.nc_top_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.nc_top_cut_z_dsb.setMaximum(9999.000000000000000)
        self.nc_top_cut_z_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_6.addWidget(self.nc_top_cut_z_dsb, 2, 1, 1, 1)

        self.nc_top_travel_z_la = QLabel(self.nc_area_top_page)
        self.nc_top_travel_z_la.setObjectName(u"nc_top_travel_z_la")

        self.gridLayout_6.addWidget(self.nc_top_travel_z_la, 3, 0, 1, 1)

        self.nc_top_z_feed_rate_la = QLabel(self.nc_area_top_page)
        self.nc_top_z_feed_rate_la.setObjectName(u"nc_top_z_feed_rate_la")

        self.gridLayout_6.addWidget(self.nc_top_z_feed_rate_la, 6, 0, 1, 1)

        self.nc_top_tool_diameter_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_tool_diameter_dsb.setObjectName(u"nc_top_tool_diameter_dsb")
        self.nc_top_tool_diameter_dsb.setDecimals(4)
        self.nc_top_tool_diameter_dsb.setMinimum(0.010000000000000)
        self.nc_top_tool_diameter_dsb.setMaximum(100.000000000000000)
        self.nc_top_tool_diameter_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_6.addWidget(self.nc_top_tool_diameter_dsb, 0, 1, 1, 1)

        self.nc_top_spindle_speed_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_spindle_speed_dsb.setObjectName(u"nc_top_spindle_speed_dsb")
        self.nc_top_spindle_speed_dsb.setAccelerated(True)
        self.nc_top_spindle_speed_dsb.setDecimals(2)
        self.nc_top_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.nc_top_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_6.addWidget(self.nc_top_spindle_speed_dsb, 4, 1, 1, 1)

        self.nc_top_overlap_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_overlap_dsb.setObjectName(u"nc_top_overlap_dsb")
        self.nc_top_overlap_dsb.setAccelerated(True)
        self.nc_top_overlap_dsb.setDecimals(2)
        self.nc_top_overlap_dsb.setMinimum(0.100000000000000)
        self.nc_top_overlap_dsb.setMaximum(1.000000000000000)
        self.nc_top_overlap_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_6.addWidget(self.nc_top_overlap_dsb, 1, 1, 1, 1)

        self.nc_top_xy_feed_rate_la = QLabel(self.nc_area_top_page)
        self.nc_top_xy_feed_rate_la.setObjectName(u"nc_top_xy_feed_rate_la")

        self.gridLayout_6.addWidget(self.nc_top_xy_feed_rate_la, 5, 0, 1, 1)

        self.nc_top_z_feed_rate_dsb = QDoubleSpinBox(self.nc_area_top_page)
        self.nc_top_z_feed_rate_dsb.setObjectName(u"nc_top_z_feed_rate_dsb")
        self.nc_top_z_feed_rate_dsb.setAccelerated(True)
        self.nc_top_z_feed_rate_dsb.setDecimals(2)
        self.nc_top_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.nc_top_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_6.addWidget(self.nc_top_z_feed_rate_dsb, 6, 1, 1, 1)

        self.nc_top_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_6.addItem(self.nc_top_vertical_spacer, 7, 0, 1, 2)

        self.nc_top_generate_pb = QPushButton(self.nc_area_top_page)
        self.nc_top_generate_pb.setObjectName(u"nc_top_generate_pb")

        self.gridLayout_6.addWidget(self.nc_top_generate_pb, 8, 0, 1, 2)

        self.jobs_sw.addWidget(self.nc_area_top_page)
        self.nc_area_bottom_page = QWidget()
        self.nc_area_bottom_page.setObjectName(u"nc_area_bottom_page")
        self.gridLayout_7 = QGridLayout(self.nc_area_bottom_page)
        self.gridLayout_7.setObjectName(u"gridLayout_7")
        self.nc_bottom_travel_z_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_travel_z_la.setObjectName(u"nc_bottom_travel_z_la")

        self.gridLayout_7.addWidget(self.nc_bottom_travel_z_la, 3, 0, 1, 1)

        self.nc_bottom_generate_pb = QPushButton(self.nc_area_bottom_page)
        self.nc_bottom_generate_pb.setObjectName(u"nc_bottom_generate_pb")

        self.gridLayout_7.addWidget(self.nc_bottom_generate_pb, 9, 0, 1, 2)

        self.nc_bottom_spindle_speed_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_spindle_speed_la.setObjectName(u"nc_bottom_spindle_speed_la")

        self.gridLayout_7.addWidget(self.nc_bottom_spindle_speed_la, 4, 0, 1, 1)

        self.nc_bottom_tool_diameter_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_tool_diameter_dsb.setObjectName(u"nc_bottom_tool_diameter_dsb")
        self.nc_bottom_tool_diameter_dsb.setAccelerated(True)
        self.nc_bottom_tool_diameter_dsb.setDecimals(4)
        self.nc_bottom_tool_diameter_dsb.setMinimum(0.010000000000000)
        self.nc_bottom_tool_diameter_dsb.setMaximum(100.000000000000000)
        self.nc_bottom_tool_diameter_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_tool_diameter_dsb, 0, 1, 1, 1)

        self.nc_bottom_overlap_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_overlap_dsb.setObjectName(u"nc_bottom_overlap_dsb")
        self.nc_bottom_overlap_dsb.setDecimals(2)
        self.nc_bottom_overlap_dsb.setMinimum(0.010000000000000)
        self.nc_bottom_overlap_dsb.setMaximum(1.000000000000000)
        self.nc_bottom_overlap_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_overlap_dsb, 1, 1, 1, 1)

        self.nc_bottom_cut_z_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_cut_z_dsb.setObjectName(u"nc_bottom_cut_z_dsb")
        self.nc_bottom_cut_z_dsb.setAccelerated(True)
        self.nc_bottom_cut_z_dsb.setDecimals(4)
        self.nc_bottom_cut_z_dsb.setMinimum(-9999.000000000000000)
        self.nc_bottom_cut_z_dsb.setMaximum(9999.000000000000000)
        self.nc_bottom_cut_z_dsb.setSingleStep(0.000100000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_cut_z_dsb, 2, 1, 1, 1)

        self.nc_bottom_cut_z_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_cut_z_la.setObjectName(u"nc_bottom_cut_z_la")

        self.gridLayout_7.addWidget(self.nc_bottom_cut_z_la, 2, 0, 1, 1)

        self.nc_bottom_z_feed_rate_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_z_feed_rate_dsb.setObjectName(u"nc_bottom_z_feed_rate_dsb")
        self.nc_bottom_z_feed_rate_dsb.setAccelerated(True)
        self.nc_bottom_z_feed_rate_dsb.setDecimals(2)
        self.nc_bottom_z_feed_rate_dsb.setMinimum(1.000000000000000)
        self.nc_bottom_z_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_z_feed_rate_dsb, 7, 1, 1, 1)

        self.nc_bottom_overlap_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_overlap_la.setObjectName(u"nc_bottom_overlap_la")

        self.gridLayout_7.addWidget(self.nc_bottom_overlap_la, 1, 0, 1, 1)

        self.nc_bottom_tool_diameter_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_tool_diameter_la.setObjectName(u"nc_bottom_tool_diameter_la")

        self.gridLayout_7.addWidget(self.nc_bottom_tool_diameter_la, 0, 0, 1, 1)

        self.nc_bottom_vertical_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_7.addItem(self.nc_bottom_vertical_spacer, 8, 0, 1, 2)

        self.nc_bottom_spindle_speed_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_spindle_speed_dsb.setObjectName(u"nc_bottom_spindle_speed_dsb")
        self.nc_bottom_spindle_speed_dsb.setAccelerated(True)
        self.nc_bottom_spindle_speed_dsb.setDecimals(2)
        self.nc_bottom_spindle_speed_dsb.setMinimum(0.000000000000000)
        self.nc_bottom_spindle_speed_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_spindle_speed_dsb, 4, 1, 1, 1)

        self.nc_bottom_travel_z_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_travel_z_dsb.setObjectName(u"nc_bottom_travel_z_dsb")
        self.nc_bottom_travel_z_dsb.setAccelerated(True)
        self.nc_bottom_travel_z_dsb.setDecimals(2)
        self.nc_bottom_travel_z_dsb.setMinimum(-9999.000000000000000)
        self.nc_bottom_travel_z_dsb.setMaximum(9999.000000000000000)
        self.nc_bottom_travel_z_dsb.setSingleStep(0.010000000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_travel_z_dsb, 3, 1, 1, 1)

        self.nc_bottom_xy_feed_rate_dsb = QDoubleSpinBox(self.nc_area_bottom_page)
        self.nc_bottom_xy_feed_rate_dsb.setObjectName(u"nc_bottom_xy_feed_rate_dsb")
        self.nc_bottom_xy_feed_rate_dsb.setAccelerated(True)
        self.nc_bottom_xy_feed_rate_dsb.setDecimals(2)
        self.nc_bottom_xy_feed_rate_dsb.setMinimum(1.000000000000000)
        self.nc_bottom_xy_feed_rate_dsb.setMaximum(9999.000000000000000)

        self.gridLayout_7.addWidget(self.nc_bottom_xy_feed_rate_dsb, 6, 1, 1, 1)

        self.nc_bottom_z_feed_rate_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_z_feed_rate_la.setObjectName(u"nc_bottom_z_feed_rate_la")

        self.gridLayout_7.addWidget(self.nc_bottom_z_feed_rate_la, 7, 0, 1, 1)

        self.nc_bottom_xy_feed_rate_la = QLabel(self.nc_area_bottom_page)
        self.nc_bottom_xy_feed_rate_la.setObjectName(u"nc_bottom_xy_feed_rate_la")

        self.gridLayout_7.addWidget(self.nc_bottom_xy_feed_rate_la, 6, 0, 1, 1)

        self.jobs_sw.addWidget(self.nc_area_bottom_page)

        self.verticalLayout_8.addWidget(self.jobs_sw)

        self.prepare_widget.addTab(self.create_job_tab, "")

        self.verticalLayout_2.addWidget(self.prepare_widget)


        self.horizontalLayout_6.addLayout(self.verticalLayout_2)

        self.verticalLayout_9 = QVBoxLayout()
        self.verticalLayout_9.setObjectName(u"verticalLayout_9")
        self.viewCanvasWidget = VispyCanvas(self.view_tab)
        self.viewCanvasWidget.setObjectName(u"viewCanvasWidget")
        sizePolicy.setHeightForWidth(self.viewCanvasWidget.sizePolicy().hasHeightForWidth())
        self.viewCanvasWidget.setSizePolicy(sizePolicy)

        self.verticalLayout_9.addWidget(self.viewCanvasWidget)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer)

        self.top_view_pb = QPushButton(self.view_tab)
        self.top_view_pb.setObjectName(u"top_view_pb")

        self.horizontalLayout_3.addWidget(self.top_view_pb)

        self.bottom_view_pb = QPushButton(self.view_tab)
        self.bottom_view_pb.setObjectName(u"bottom_view_pb")

        self.horizontalLayout_3.addWidget(self.bottom_view_pb)


        self.verticalLayout_9.addLayout(self.horizontalLayout_3)


        self.horizontalLayout_6.addLayout(self.verticalLayout_9)


        self.horizontalLayout_8.addLayout(self.horizontalLayout_6)

        self.main_tab_widget.addTab(self.view_tab, "")
        self.control_tab = QWidget()
        self.control_tab.setObjectName(u"control_tab")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.control_tab.sizePolicy().hasHeightForWidth())
        self.control_tab.setSizePolicy(sizePolicy4)
        self.control_tab.setFont(font)
        self.horizontalLayout_5 = QHBoxLayout(self.control_tab)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.ctrl_tab_widget = QTabWidget(self.control_tab)
        self.ctrl_tab_widget.setObjectName(u"ctrl_tab_widget")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.ctrl_tab_widget.sizePolicy().hasHeightForWidth())
        self.ctrl_tab_widget.setSizePolicy(sizePolicy5)
        self.gcode_load = QWidget()
        self.gcode_load.setObjectName(u"gcode_load")
        sizePolicy3.setHeightForWidth(self.gcode_load.sizePolicy().hasHeightForWidth())
        self.gcode_load.setSizePolicy(sizePolicy3)
        self.verticalLayout_11 = QVBoxLayout(self.gcode_load)
        self.verticalLayout_11.setSpacing(0)
        self.verticalLayout_11.setObjectName(u"verticalLayout_11")
        self.verticalLayout_11.setContentsMargins(0, 0, 0, 0)
        self.gcode_tw = QTableWidget(self.gcode_load)
        if (self.gcode_tw.columnCount() < 2):
            self.gcode_tw.setColumnCount(2)
        __qtablewidgetitem2 = QTableWidgetItem()
        self.gcode_tw.setHorizontalHeaderItem(0, __qtablewidgetitem2)
        __qtablewidgetitem3 = QTableWidgetItem()
        self.gcode_tw.setHorizontalHeaderItem(1, __qtablewidgetitem3)
        self.gcode_tw.setObjectName(u"gcode_tw")
        sizePolicy6 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(self.gcode_tw.sizePolicy().hasHeightForWidth())
        self.gcode_tw.setSizePolicy(sizePolicy6)
        self.gcode_tw.setMinimumSize(QSize(320, 0))
        self.gcode_tw.setMaximumSize(QSize(320, 16777215))
        self.gcode_tw.setFrameShape(QFrame.Shape.NoFrame)
        self.gcode_tw.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.gcode_tw.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.gcode_tw.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectItems)
        self.gcode_tw.setShowGrid(False)
        self.gcode_tw.setColumnCount(2)
        self.gcode_tw.horizontalHeader().setCascadingSectionResizes(True)

        self.verticalLayout_11.addWidget(self.gcode_tw)

        self.horizontalLayout_10 = QHBoxLayout()
        self.horizontalLayout_10.setObjectName(u"horizontalLayout_10")
        self.horizontalLayout_10.setContentsMargins(-1, 10, -1, 10)
        self.upload_temp_tb = QToolButton(self.gcode_load)
        self.upload_temp_tb.setObjectName(u"upload_temp_tb")
        self.upload_temp_tb.setMinimumSize(QSize(50, 50))
        icon1 = QIcon()
        icon1.addFile(u":/resources/resources/icons/upload-file.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon1.addFile(u":/resources/resources/icons/upload-file.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        icon1.addFile(u":/resources/resources/icons/upload-file.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon1.addFile(u":/resources/resources/icons/upload-file.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.upload_temp_tb.setIcon(icon1)
        self.upload_temp_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_10.addWidget(self.upload_temp_tb)

        self.open_gcode_tb = QToolButton(self.gcode_load)
        self.open_gcode_tb.setObjectName(u"open_gcode_tb")
        sizePolicy3.setHeightForWidth(self.open_gcode_tb.sizePolicy().hasHeightForWidth())
        self.open_gcode_tb.setSizePolicy(sizePolicy3)
        self.open_gcode_tb.setMinimumSize(QSize(50, 50))
        icon2 = QIcon()
        icon2.addFile(u":/resources/resources/icons/open-folder.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.open_gcode_tb.setIcon(icon2)
        self.open_gcode_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_10.addWidget(self.open_gcode_tb)

        self.remove_gcode_tb = QToolButton(self.gcode_load)
        self.remove_gcode_tb.setObjectName(u"remove_gcode_tb")
        self.remove_gcode_tb.setMinimumSize(QSize(50, 50))
        icon3 = QIcon()
        icon3.addFile(u":/resources/resources/icons/delete.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.remove_gcode_tb.setIcon(icon3)
        self.remove_gcode_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_10.addWidget(self.remove_gcode_tb)


        self.verticalLayout_11.addLayout(self.horizontalLayout_10)

        self.ctrl_tab_widget.addTab(self.gcode_load, "")
        self.sender_tab = QWidget()
        self.sender_tab.setObjectName(u"sender_tab")
        sizePolicy3.setHeightForWidth(self.sender_tab.sizePolicy().hasHeightForWidth())
        self.sender_tab.setSizePolicy(sizePolicy3)
        self.verticalLayout_10 = QVBoxLayout(self.sender_tab)
        self.verticalLayout_10.setObjectName(u"verticalLayout_10")
        self.verticalLayout_10.setContentsMargins(0, 0, 0, 0)
        self.controlsVerticalLayout = QVBoxLayout()
        self.controlsVerticalLayout.setObjectName(u"controlsVerticalLayout")
        self.controlsVerticalLayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.droGridLayout = QGridLayout()
        self.droGridLayout.setObjectName(u"droGridLayout")
        self.droGridLayout.setHorizontalSpacing(0)
        self.droGridLayout.setVerticalSpacing(2)
        self.droGridLayout.setContentsMargins(0, 0, 0, 0)
        self.zero_xy_pb = QPushButton(self.sender_tab)
        self.zero_xy_pb.setObjectName(u"zero_xy_pb")
        sizePolicy7 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.MinimumExpanding)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.zero_xy_pb.sizePolicy().hasHeightForWidth())
        self.zero_xy_pb.setSizePolicy(sizePolicy7)
        self.zero_xy_pb.setMinimumSize(QSize(0, 20))
        self.zero_xy_pb.setMaximumSize(QSize(16777215, 23))
        self.zero_xy_pb.setFont(font)

        self.droGridLayout.addWidget(self.zero_xy_pb, 3, 0, 1, 1)

        self.zero_y_pb = QPushButton(self.sender_tab)
        self.zero_y_pb.setObjectName(u"zero_y_pb")
        sizePolicy7.setHeightForWidth(self.zero_y_pb.sizePolicy().hasHeightForWidth())
        self.zero_y_pb.setSizePolicy(sizePolicy7)
        self.zero_y_pb.setMinimumSize(QSize(0, 20))
        self.zero_y_pb.setMaximumSize(QSize(16777215, 23))
        self.zero_y_pb.setFont(font)

        self.droGridLayout.addWidget(self.zero_y_pb, 3, 2, 1, 1)

        self.z_axis_l = QLabel(self.sender_tab)
        self.z_axis_l.setObjectName(u"z_axis_l")
        sizePolicy7.setHeightForWidth(self.z_axis_l.sizePolicy().hasHeightForWidth())
        self.z_axis_l.setSizePolicy(sizePolicy7)
        self.z_axis_l.setMinimumSize(QSize(0, 12))
        self.z_axis_l.setMaximumSize(QSize(16777215, 13))
        self.z_axis_l.setFont(font)
        self.z_axis_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.z_axis_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.z_axis_l, 0, 3, 1, 1)

        self.wpos_y_l = QLabel(self.sender_tab)
        self.wpos_y_l.setObjectName(u"wpos_y_l")
        sizePolicy7.setHeightForWidth(self.wpos_y_l.sizePolicy().hasHeightForWidth())
        self.wpos_y_l.setSizePolicy(sizePolicy7)
        self.wpos_y_l.setMinimumSize(QSize(0, 12))
        self.wpos_y_l.setMaximumSize(QSize(16777215, 13))
        self.wpos_y_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_y_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.wpos_y_l, 2, 2, 1, 1)

        self.wpos_l = QLabel(self.sender_tab)
        self.wpos_l.setObjectName(u"wpos_l")
        sizePolicy7.setHeightForWidth(self.wpos_l.sizePolicy().hasHeightForWidth())
        self.wpos_l.setSizePolicy(sizePolicy7)
        self.wpos_l.setMinimumSize(QSize(0, 12))
        self.wpos_l.setMaximumSize(QSize(16777215, 13))
        self.wpos_l.setFont(font)
        self.wpos_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.wpos_l, 2, 0, 1, 1)

        self.zero_z_pb = QPushButton(self.sender_tab)
        self.zero_z_pb.setObjectName(u"zero_z_pb")
        sizePolicy7.setHeightForWidth(self.zero_z_pb.sizePolicy().hasHeightForWidth())
        self.zero_z_pb.setSizePolicy(sizePolicy7)
        self.zero_z_pb.setMinimumSize(QSize(0, 20))
        self.zero_z_pb.setMaximumSize(QSize(16777215, 23))
        self.zero_z_pb.setFont(font)

        self.droGridLayout.addWidget(self.zero_z_pb, 3, 3, 1, 1)

        self.mpos_y_l = QLabel(self.sender_tab)
        self.mpos_y_l.setObjectName(u"mpos_y_l")
        sizePolicy7.setHeightForWidth(self.mpos_y_l.sizePolicy().hasHeightForWidth())
        self.mpos_y_l.setSizePolicy(sizePolicy7)
        self.mpos_y_l.setMinimumSize(QSize(0, 12))
        self.mpos_y_l.setMaximumSize(QSize(16777215, 13))
        self.mpos_y_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_y_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.mpos_y_l, 1, 2, 1, 1)

        self.mpos_z_l = QLabel(self.sender_tab)
        self.mpos_z_l.setObjectName(u"mpos_z_l")
        sizePolicy7.setHeightForWidth(self.mpos_z_l.sizePolicy().hasHeightForWidth())
        self.mpos_z_l.setSizePolicy(sizePolicy7)
        self.mpos_z_l.setMinimumSize(QSize(0, 12))
        self.mpos_z_l.setMaximumSize(QSize(16777215, 13))
        self.mpos_z_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_z_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.mpos_z_l, 1, 3, 1, 1)

        self.x_axis_l = QLabel(self.sender_tab)
        self.x_axis_l.setObjectName(u"x_axis_l")
        sizePolicy7.setHeightForWidth(self.x_axis_l.sizePolicy().hasHeightForWidth())
        self.x_axis_l.setSizePolicy(sizePolicy7)
        self.x_axis_l.setMinimumSize(QSize(0, 12))
        self.x_axis_l.setMaximumSize(QSize(16777215, 13))
        self.x_axis_l.setFont(font)
        self.x_axis_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.x_axis_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.x_axis_l, 0, 1, 1, 1)

        self.wpos_x_l = QLabel(self.sender_tab)
        self.wpos_x_l.setObjectName(u"wpos_x_l")
        sizePolicy7.setHeightForWidth(self.wpos_x_l.sizePolicy().hasHeightForWidth())
        self.wpos_x_l.setSizePolicy(sizePolicy7)
        self.wpos_x_l.setMinimumSize(QSize(0, 12))
        self.wpos_x_l.setMaximumSize(QSize(16777215, 13))
        self.wpos_x_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_x_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.wpos_x_l, 2, 1, 1, 1)

        self.axis_l = QLabel(self.sender_tab)
        self.axis_l.setObjectName(u"axis_l")
        sizePolicy7.setHeightForWidth(self.axis_l.sizePolicy().hasHeightForWidth())
        self.axis_l.setSizePolicy(sizePolicy7)
        self.axis_l.setMinimumSize(QSize(0, 12))
        self.axis_l.setMaximumSize(QSize(16777215, 13))
        self.axis_l.setFont(font)
        self.axis_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.axis_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.axis_l, 0, 0, 1, 1)

        self.mpos_l = QLabel(self.sender_tab)
        self.mpos_l.setObjectName(u"mpos_l")
        sizePolicy7.setHeightForWidth(self.mpos_l.sizePolicy().hasHeightForWidth())
        self.mpos_l.setSizePolicy(sizePolicy7)
        self.mpos_l.setMinimumSize(QSize(0, 12))
        self.mpos_l.setMaximumSize(QSize(16777215, 13))
        self.mpos_l.setFont(font)
        self.mpos_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.mpos_l, 1, 0, 1, 1)

        self.wpos_z_l = QLabel(self.sender_tab)
        self.wpos_z_l.setObjectName(u"wpos_z_l")
        sizePolicy7.setHeightForWidth(self.wpos_z_l.sizePolicy().hasHeightForWidth())
        self.wpos_z_l.setSizePolicy(sizePolicy7)
        self.wpos_z_l.setMinimumSize(QSize(0, 12))
        self.wpos_z_l.setMaximumSize(QSize(16777215, 13))
        self.wpos_z_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_z_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.wpos_z_l, 2, 3, 1, 1)

        self.zero_x_pb = QPushButton(self.sender_tab)
        self.zero_x_pb.setObjectName(u"zero_x_pb")
        sizePolicy7.setHeightForWidth(self.zero_x_pb.sizePolicy().hasHeightForWidth())
        self.zero_x_pb.setSizePolicy(sizePolicy7)
        self.zero_x_pb.setMinimumSize(QSize(0, 20))
        self.zero_x_pb.setMaximumSize(QSize(16777215, 23))
        self.zero_x_pb.setFont(font)

        self.droGridLayout.addWidget(self.zero_x_pb, 3, 1, 1, 1)

        self.y_axis_l = QLabel(self.sender_tab)
        self.y_axis_l.setObjectName(u"y_axis_l")
        sizePolicy7.setHeightForWidth(self.y_axis_l.sizePolicy().hasHeightForWidth())
        self.y_axis_l.setSizePolicy(sizePolicy7)
        self.y_axis_l.setMinimumSize(QSize(0, 12))
        self.y_axis_l.setMaximumSize(QSize(16777215, 13))
        self.y_axis_l.setFont(font)
        self.y_axis_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.y_axis_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.y_axis_l, 0, 2, 1, 1)

        self.mpos_x_l = QLabel(self.sender_tab)
        self.mpos_x_l.setObjectName(u"mpos_x_l")
        sizePolicy7.setHeightForWidth(self.mpos_x_l.sizePolicy().hasHeightForWidth())
        self.mpos_x_l.setSizePolicy(sizePolicy7)
        self.mpos_x_l.setMinimumSize(QSize(0, 12))
        self.mpos_x_l.setMaximumSize(QSize(16777215, 13))
        self.mpos_x_l.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_x_l.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout.addWidget(self.mpos_x_l, 1, 1, 1, 1)


        self.controlsVerticalLayout.addLayout(self.droGridLayout)

        self.line = QFrame(self.sender_tab)
        self.line.setObjectName(u"line")
        self.line.setFrameShape(QFrame.Shape.HLine)
        self.line.setFrameShadow(QFrame.Shadow.Sunken)

        self.controlsVerticalLayout.addWidget(self.line)

        self.terminalVerticalLayout = QVBoxLayout()
        self.terminalVerticalLayout.setObjectName(u"terminalVerticalLayout")
        self.jog_probe_tab_widget = QTabWidget(self.sender_tab)
        self.jog_probe_tab_widget.setObjectName(u"jog_probe_tab_widget")
        sizePolicy8 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(self.jog_probe_tab_widget.sizePolicy().hasHeightForWidth())
        self.jog_probe_tab_widget.setSizePolicy(sizePolicy8)
        self.jog_probe_tab_widget.setMinimumSize(QSize(0, 0))
        self.jog_probe_tab_widget.setTabPosition(QTabWidget.TabPosition.North)
        self.jog_probe_tab_widget.setTabBarAutoHide(True)
        self.jog_tab = QWidget()
        self.jog_tab.setObjectName(u"jog_tab")
        self.jog_tab.setEnabled(True)
        self.horizontalLayout_19 = QHBoxLayout(self.jog_tab)
        self.horizontalLayout_19.setObjectName(u"horizontalLayout_19")
        self.verticalLayout_18 = QVBoxLayout()
        self.verticalLayout_18.setObjectName(u"verticalLayout_18")
        self.jogGridlayout = QGridLayout()
        self.jogGridlayout.setObjectName(u"jogGridlayout")
        self.zMoveGridLayout = QGridLayout()
        self.zMoveGridLayout.setObjectName(u"zMoveGridLayout")
        self.zMoveGridLayout.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.z_plus_pb = QPushButton(self.jog_tab)
        self.z_plus_pb.setObjectName(u"z_plus_pb")
        sizePolicy3.setHeightForWidth(self.z_plus_pb.sizePolicy().hasHeightForWidth())
        self.z_plus_pb.setSizePolicy(sizePolicy3)
        self.z_plus_pb.setMinimumSize(QSize(0, 24))
        self.z_plus_pb.setMaximumSize(QSize(100, 16777215))
        icon4 = QIcon()
        icon4.addFile(u":/resources/resources/icons/north-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.z_plus_pb.setIcon(icon4)

        self.zMoveGridLayout.addWidget(self.z_plus_pb, 0, 0, 1, 1)

        self.z_minus_pb = QPushButton(self.jog_tab)
        self.z_minus_pb.setObjectName(u"z_minus_pb")
        sizePolicy3.setHeightForWidth(self.z_minus_pb.sizePolicy().hasHeightForWidth())
        self.z_minus_pb.setSizePolicy(sizePolicy3)
        self.z_minus_pb.setMinimumSize(QSize(0, 24))
        self.z_minus_pb.setMaximumSize(QSize(100, 16777215))
        icon5 = QIcon()
        icon5.addFile(u":/resources/resources/icons/south-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.z_minus_pb.setIcon(icon5)

        self.zMoveGridLayout.addWidget(self.z_minus_pb, 1, 0, 1, 1)


        self.jogGridlayout.addLayout(self.zMoveGridLayout, 2, 0, 1, 1)

        self.xyMoveGridLayout = QGridLayout()
        self.xyMoveGridLayout.setObjectName(u"xyMoveGridLayout")
        self.xyMoveGridLayout.setContentsMargins(0, 0, 0, 0)
        self.x_minus_y_plus_pb = QToolButton(self.jog_tab)
        self.x_minus_y_plus_pb.setObjectName(u"x_minus_y_plus_pb")
        sizePolicy3.setHeightForWidth(self.x_minus_y_plus_pb.sizePolicy().hasHeightForWidth())
        self.x_minus_y_plus_pb.setSizePolicy(sizePolicy3)
        self.x_minus_y_plus_pb.setMinimumSize(QSize(0, 22))
        self.x_minus_y_plus_pb.setMaximumSize(QSize(50, 16777215))
        icon6 = QIcon()
        icon6.addFile(u":/resources/resources/icons/north-west-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_minus_y_plus_pb.setIcon(icon6)

        self.xyMoveGridLayout.addWidget(self.x_minus_y_plus_pb, 0, 0, 1, 1)

        self.x_plus_y_minus_pb = QToolButton(self.jog_tab)
        self.x_plus_y_minus_pb.setObjectName(u"x_plus_y_minus_pb")
        sizePolicy3.setHeightForWidth(self.x_plus_y_minus_pb.sizePolicy().hasHeightForWidth())
        self.x_plus_y_minus_pb.setSizePolicy(sizePolicy3)
        self.x_plus_y_minus_pb.setMinimumSize(QSize(0, 22))
        self.x_plus_y_minus_pb.setMaximumSize(QSize(50, 16777215))
        icon7 = QIcon()
        icon7.addFile(u":/resources/resources/icons/south-east-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_plus_y_minus_pb.setIcon(icon7)

        self.xyMoveGridLayout.addWidget(self.x_plus_y_minus_pb, 2, 2, 1, 1)

        self.x_minus_pb = QToolButton(self.jog_tab)
        self.x_minus_pb.setObjectName(u"x_minus_pb")
        sizePolicy3.setHeightForWidth(self.x_minus_pb.sizePolicy().hasHeightForWidth())
        self.x_minus_pb.setSizePolicy(sizePolicy3)
        self.x_minus_pb.setMinimumSize(QSize(0, 22))
        self.x_minus_pb.setMaximumSize(QSize(50, 16777215))
        icon8 = QIcon()
        icon8.addFile(u":/resources/resources/icons/west-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_minus_pb.setIcon(icon8)

        self.xyMoveGridLayout.addWidget(self.x_minus_pb, 1, 0, 1, 1)

        self.x_minus_y_minus_pb = QToolButton(self.jog_tab)
        self.x_minus_y_minus_pb.setObjectName(u"x_minus_y_minus_pb")
        sizePolicy3.setHeightForWidth(self.x_minus_y_minus_pb.sizePolicy().hasHeightForWidth())
        self.x_minus_y_minus_pb.setSizePolicy(sizePolicy3)
        self.x_minus_y_minus_pb.setMinimumSize(QSize(0, 22))
        self.x_minus_y_minus_pb.setMaximumSize(QSize(50, 16777215))
        icon9 = QIcon()
        icon9.addFile(u":/resources/resources/icons/south-west-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_minus_y_minus_pb.setIcon(icon9)

        self.xyMoveGridLayout.addWidget(self.x_minus_y_minus_pb, 2, 0, 1, 1)

        self.y_plus_pb = QToolButton(self.jog_tab)
        self.y_plus_pb.setObjectName(u"y_plus_pb")
        sizePolicy3.setHeightForWidth(self.y_plus_pb.sizePolicy().hasHeightForWidth())
        self.y_plus_pb.setSizePolicy(sizePolicy3)
        self.y_plus_pb.setMinimumSize(QSize(0, 22))
        self.y_plus_pb.setMaximumSize(QSize(50, 16777215))
        self.y_plus_pb.setIcon(icon4)

        self.xyMoveGridLayout.addWidget(self.y_plus_pb, 0, 1, 1, 1)

        self.center_tb = QToolButton(self.jog_tab)
        self.center_tb.setObjectName(u"center_tb")
        sizePolicy3.setHeightForWidth(self.center_tb.sizePolicy().hasHeightForWidth())
        self.center_tb.setSizePolicy(sizePolicy3)
        self.center_tb.setMinimumSize(QSize(0, 22))
        self.center_tb.setMaximumSize(QSize(50, 16777215))
        icon10 = QIcon()
        icon10.addFile(u":/resources/resources/icons/circle.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.center_tb.setIcon(icon10)

        self.xyMoveGridLayout.addWidget(self.center_tb, 1, 1, 1, 1)

        self.y_minus_pb = QToolButton(self.jog_tab)
        self.y_minus_pb.setObjectName(u"y_minus_pb")
        sizePolicy3.setHeightForWidth(self.y_minus_pb.sizePolicy().hasHeightForWidth())
        self.y_minus_pb.setSizePolicy(sizePolicy3)
        self.y_minus_pb.setMinimumSize(QSize(0, 22))
        self.y_minus_pb.setMaximumSize(QSize(50, 16777215))
        self.y_minus_pb.setIcon(icon5)

        self.xyMoveGridLayout.addWidget(self.y_minus_pb, 2, 1, 1, 1)

        self.x_plus_y_plus_pb = QToolButton(self.jog_tab)
        self.x_plus_y_plus_pb.setObjectName(u"x_plus_y_plus_pb")
        sizePolicy3.setHeightForWidth(self.x_plus_y_plus_pb.sizePolicy().hasHeightForWidth())
        self.x_plus_y_plus_pb.setSizePolicy(sizePolicy3)
        self.x_plus_y_plus_pb.setMinimumSize(QSize(0, 22))
        self.x_plus_y_plus_pb.setMaximumSize(QSize(50, 16777215))
        icon11 = QIcon()
        icon11.addFile(u":/resources/resources/icons/north-east-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_plus_y_plus_pb.setIcon(icon11)

        self.xyMoveGridLayout.addWidget(self.x_plus_y_plus_pb, 0, 2, 1, 1)

        self.x_plus_pb = QToolButton(self.jog_tab)
        self.x_plus_pb.setObjectName(u"x_plus_pb")
        sizePolicy3.setHeightForWidth(self.x_plus_pb.sizePolicy().hasHeightForWidth())
        self.x_plus_pb.setSizePolicy(sizePolicy3)
        self.x_plus_pb.setMinimumSize(QSize(0, 22))
        self.x_plus_pb.setMaximumSize(QSize(50, 16777215))
        icon12 = QIcon()
        icon12.addFile(u":/resources/resources/icons/east-arrow.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.x_plus_pb.setIcon(icon12)

        self.xyMoveGridLayout.addWidget(self.x_plus_pb, 1, 2, 1, 1)


        self.jogGridlayout.addLayout(self.xyMoveGridLayout, 0, 0, 1, 1)

        self.zStepAdjustmentVerticalLayout = QVBoxLayout()
        self.zStepAdjustmentVerticalLayout.setObjectName(u"zStepAdjustmentVerticalLayout")
        self.horizontalLayout_14 = QHBoxLayout()
        self.horizontalLayout_14.setObjectName(u"horizontalLayout_14")
        self.horizontalLayout_14.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.z_jog_l_2 = QLabel(self.jog_tab)
        self.z_jog_l_2.setObjectName(u"z_jog_l_2")
        sizePolicy3.setHeightForWidth(self.z_jog_l_2.sizePolicy().hasHeightForWidth())
        self.z_jog_l_2.setSizePolicy(sizePolicy3)
        self.z_jog_l_2.setMinimumSize(QSize(0, 20))
        self.z_jog_l_2.setMaximumSize(QSize(16777215, 23))
        self.z_jog_l_2.setFont(font)

        self.horizontalLayout_14.addWidget(self.z_jog_l_2)

        self.z_step_cb = QComboBox(self.jog_tab)
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.addItem("")
        self.z_step_cb.setObjectName(u"z_step_cb")
        sizePolicy3.setHeightForWidth(self.z_step_cb.sizePolicy().hasHeightForWidth())
        self.z_step_cb.setSizePolicy(sizePolicy3)
        self.z_step_cb.setMinimumSize(QSize(75, 20))
        self.z_step_cb.setMaximumSize(QSize(75, 16777215))
        self.z_step_cb.setFont(font)

        self.horizontalLayout_14.addWidget(self.z_step_cb)


        self.zStepAdjustmentVerticalLayout.addLayout(self.horizontalLayout_14)

        self.gridLayout_18 = QGridLayout()
        self.gridLayout_18.setObjectName(u"gridLayout_18")
        self.z_step_val_dsb = QDoubleSpinBox(self.jog_tab)
        self.z_step_val_dsb.setObjectName(u"z_step_val_dsb")
        self.z_step_val_dsb.setMinimumSize(QSize(70, 20))
        self.z_step_val_dsb.setMaximumSize(QSize(70, 16777215))
        self.z_step_val_dsb.setFont(font)
        self.z_step_val_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.z_step_val_dsb.setMinimum(0.010000000000000)
        self.z_step_val_dsb.setMaximum(1000.000000000000000)
        self.z_step_val_dsb.setSingleStep(0.100000000000000)
        self.z_step_val_dsb.setValue(0.100000000000000)

        self.gridLayout_18.addWidget(self.z_step_val_dsb, 1, 1, 1, 1)

        self.z_mul_10_pb = QPushButton(self.jog_tab)
        self.z_mul_10_pb.setObjectName(u"z_mul_10_pb")
        sizePolicy3.setHeightForWidth(self.z_mul_10_pb.sizePolicy().hasHeightForWidth())
        self.z_mul_10_pb.setSizePolicy(sizePolicy3)
        self.z_mul_10_pb.setMinimumSize(QSize(0, 23))
        self.z_mul_10_pb.setMaximumSize(QSize(50, 16777215))
        font1 = QFont()
        font1.setPointSize(8)
        font1.setBold(True)
        self.z_mul_10_pb.setFont(font1)
        self.z_mul_10_pb.setAutoRepeat(False)

        self.gridLayout_18.addWidget(self.z_mul_10_pb, 1, 2, 1, 1)

        self.z_div_10_pb = QPushButton(self.jog_tab)
        self.z_div_10_pb.setObjectName(u"z_div_10_pb")
        sizePolicy3.setHeightForWidth(self.z_div_10_pb.sizePolicy().hasHeightForWidth())
        self.z_div_10_pb.setSizePolicy(sizePolicy3)
        self.z_div_10_pb.setMinimumSize(QSize(0, 23))
        self.z_div_10_pb.setMaximumSize(QSize(50, 16777215))
        self.z_div_10_pb.setFont(font)
        self.z_div_10_pb.setAutoRepeat(False)

        self.gridLayout_18.addWidget(self.z_div_10_pb, 1, 0, 1, 1)

        self.z_minus_1_pb = QPushButton(self.jog_tab)
        self.z_minus_1_pb.setObjectName(u"z_minus_1_pb")
        sizePolicy3.setHeightForWidth(self.z_minus_1_pb.sizePolicy().hasHeightForWidth())
        self.z_minus_1_pb.setSizePolicy(sizePolicy3)
        self.z_minus_1_pb.setMinimumSize(QSize(70, 23))
        self.z_minus_1_pb.setMaximumSize(QSize(70, 16777215))
        self.z_minus_1_pb.setFont(font)
        self.z_minus_1_pb.setAutoRepeat(True)

        self.gridLayout_18.addWidget(self.z_minus_1_pb, 2, 1, 1, 1)

        self.z_plus_1_pb = QPushButton(self.jog_tab)
        self.z_plus_1_pb.setObjectName(u"z_plus_1_pb")
        sizePolicy3.setHeightForWidth(self.z_plus_1_pb.sizePolicy().hasHeightForWidth())
        self.z_plus_1_pb.setSizePolicy(sizePolicy3)
        self.z_plus_1_pb.setMinimumSize(QSize(70, 23))
        self.z_plus_1_pb.setMaximumSize(QSize(70, 16777215))
        self.z_plus_1_pb.setFont(font)
        self.z_plus_1_pb.setAutoRepeat(True)

        self.gridLayout_18.addWidget(self.z_plus_1_pb, 0, 1, 1, 1)


        self.zStepAdjustmentVerticalLayout.addLayout(self.gridLayout_18)


        self.jogGridlayout.addLayout(self.zStepAdjustmentVerticalLayout, 2, 1, 1, 1)

        self.xyStepAdjustmentVerticalLayout = QVBoxLayout()
        self.xyStepAdjustmentVerticalLayout.setObjectName(u"xyStepAdjustmentVerticalLayout")
        self.horizontalLayout_12 = QHBoxLayout()
        self.horizontalLayout_12.setObjectName(u"horizontalLayout_12")
        self.horizontalLayout_12.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.xy_jog_l = QLabel(self.jog_tab)
        self.xy_jog_l.setObjectName(u"xy_jog_l")
        sizePolicy3.setHeightForWidth(self.xy_jog_l.sizePolicy().hasHeightForWidth())
        self.xy_jog_l.setSizePolicy(sizePolicy3)
        self.xy_jog_l.setMinimumSize(QSize(0, 0))
        self.xy_jog_l.setMaximumSize(QSize(16777215, 23))

        self.horizontalLayout_12.addWidget(self.xy_jog_l)

        self.xy_step_cb = QComboBox(self.jog_tab)
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.addItem("")
        self.xy_step_cb.setObjectName(u"xy_step_cb")
        sizePolicy3.setHeightForWidth(self.xy_step_cb.sizePolicy().hasHeightForWidth())
        self.xy_step_cb.setSizePolicy(sizePolicy3)
        self.xy_step_cb.setMinimumSize(QSize(75, 0))
        self.xy_step_cb.setMaximumSize(QSize(75, 23))

        self.horizontalLayout_12.addWidget(self.xy_step_cb)


        self.xyStepAdjustmentVerticalLayout.addLayout(self.horizontalLayout_12)

        self.gridLayout_16 = QGridLayout()
        self.gridLayout_16.setObjectName(u"gridLayout_16")
        self.xy_plus_1_pb = QPushButton(self.jog_tab)
        self.xy_plus_1_pb.setObjectName(u"xy_plus_1_pb")
        sizePolicy3.setHeightForWidth(self.xy_plus_1_pb.sizePolicy().hasHeightForWidth())
        self.xy_plus_1_pb.setSizePolicy(sizePolicy3)
        self.xy_plus_1_pb.setMinimumSize(QSize(70, 20))
        self.xy_plus_1_pb.setMaximumSize(QSize(70, 23))
        self.xy_plus_1_pb.setFont(font)
        self.xy_plus_1_pb.setAutoRepeat(True)

        self.gridLayout_16.addWidget(self.xy_plus_1_pb, 0, 1, 1, 1)

        self.xy_div_10_pb = QPushButton(self.jog_tab)
        self.xy_div_10_pb.setObjectName(u"xy_div_10_pb")
        sizePolicy3.setHeightForWidth(self.xy_div_10_pb.sizePolicy().hasHeightForWidth())
        self.xy_div_10_pb.setSizePolicy(sizePolicy3)
        self.xy_div_10_pb.setMinimumSize(QSize(50, 23))
        self.xy_div_10_pb.setMaximumSize(QSize(50, 23))
        self.xy_div_10_pb.setFont(font)
        self.xy_div_10_pb.setAutoRepeat(False)

        self.gridLayout_16.addWidget(self.xy_div_10_pb, 1, 0, 1, 1)

        self.xy_step_val_dsb = QDoubleSpinBox(self.jog_tab)
        self.xy_step_val_dsb.setObjectName(u"xy_step_val_dsb")
        sizePolicy3.setHeightForWidth(self.xy_step_val_dsb.sizePolicy().hasHeightForWidth())
        self.xy_step_val_dsb.setSizePolicy(sizePolicy3)
        self.xy_step_val_dsb.setMinimumSize(QSize(70, 23))
        self.xy_step_val_dsb.setMaximumSize(QSize(70, 23))
        self.xy_step_val_dsb.setFont(font)
        self.xy_step_val_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.xy_step_val_dsb.setMinimum(0.010000000000000)
        self.xy_step_val_dsb.setMaximum(1000.000000000000000)
        self.xy_step_val_dsb.setSingleStep(0.100000000000000)
        self.xy_step_val_dsb.setValue(0.100000000000000)

        self.gridLayout_16.addWidget(self.xy_step_val_dsb, 1, 1, 1, 1)

        self.xy_mul_10_pb = QPushButton(self.jog_tab)
        self.xy_mul_10_pb.setObjectName(u"xy_mul_10_pb")
        sizePolicy3.setHeightForWidth(self.xy_mul_10_pb.sizePolicy().hasHeightForWidth())
        self.xy_mul_10_pb.setSizePolicy(sizePolicy3)
        self.xy_mul_10_pb.setMinimumSize(QSize(50, 23))
        self.xy_mul_10_pb.setMaximumSize(QSize(50, 23))
        self.xy_mul_10_pb.setFont(font1)
        self.xy_mul_10_pb.setAutoRepeat(False)

        self.gridLayout_16.addWidget(self.xy_mul_10_pb, 1, 2, 1, 1)

        self.xy_minus_1_pb = QPushButton(self.jog_tab)
        self.xy_minus_1_pb.setObjectName(u"xy_minus_1_pb")
        sizePolicy3.setHeightForWidth(self.xy_minus_1_pb.sizePolicy().hasHeightForWidth())
        self.xy_minus_1_pb.setSizePolicy(sizePolicy3)
        self.xy_minus_1_pb.setMinimumSize(QSize(70, 23))
        self.xy_minus_1_pb.setMaximumSize(QSize(70, 23))
        self.xy_minus_1_pb.setFont(font)
        self.xy_minus_1_pb.setAutoRepeat(True)

        self.gridLayout_16.addWidget(self.xy_minus_1_pb, 2, 1, 1, 1)


        self.xyStepAdjustmentVerticalLayout.addLayout(self.gridLayout_16)


        self.jogGridlayout.addLayout(self.xyStepAdjustmentVerticalLayout, 0, 1, 1, 1)

        self.line_2 = QFrame(self.jog_tab)
        self.line_2.setObjectName(u"line_2")
        self.line_2.setLineWidth(1)
        self.line_2.setFrameShape(QFrame.Shape.HLine)
        self.line_2.setFrameShadow(QFrame.Shadow.Sunken)

        self.jogGridlayout.addWidget(self.line_2, 1, 1, 1, 1)

        self.line_5 = QFrame(self.jog_tab)
        self.line_5.setObjectName(u"line_5")
        self.line_5.setFrameShape(QFrame.Shape.HLine)
        self.line_5.setFrameShadow(QFrame.Shadow.Sunken)

        self.jogGridlayout.addWidget(self.line_5, 1, 0, 1, 1)


        self.verticalLayout_18.addLayout(self.jogGridlayout)

        self.overrides_line = QFrame(self.jog_tab)
        self.overrides_line.setObjectName(u"overrides_line")
        self.overrides_line.setFrameShape(QFrame.Shape.HLine)
        self.overrides_line.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_18.addWidget(self.overrides_line)

        self.overridesGridLayout = QGridLayout()
        self.overridesGridLayout.setObjectName(u"overridesGridLayout")
        self.feed_ov_title_l = QLabel(self.jog_tab)
        self.feed_ov_title_l.setObjectName(u"feed_ov_title_l")

        self.overridesGridLayout.addWidget(self.feed_ov_title_l, 0, 0, 1, 1)

        self.feed_ov_sl = QSlider(self.jog_tab)
        self.feed_ov_sl.setObjectName(u"feed_ov_sl")
        self.feed_ov_sl.setMinimumSize(QSize(100, 0))
        self.feed_ov_sl.setMinimum(10)
        self.feed_ov_sl.setMaximum(200)
        self.feed_ov_sl.setPageStep(10)
        self.feed_ov_sl.setValue(100)
        self.feed_ov_sl.setOrientation(Qt.Orientation.Horizontal)
        self.feed_ov_sl.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.feed_ov_sl.setTickInterval(10)

        self.overridesGridLayout.addWidget(self.feed_ov_sl, 0, 1, 1, 1)

        self.feed_ov_sb = SaturatingSpinBox(self.jog_tab)
        self.feed_ov_sb.setObjectName(u"feed_ov_sb")
        self.feed_ov_sb.setMinimumSize(QSize(0, 23))
        self.feed_ov_sb.setKeyboardTracking(False)
        self.feed_ov_sb.setMinimum(10)
        self.feed_ov_sb.setMaximum(200)
        self.feed_ov_sb.setSingleStep(1)
        self.feed_ov_sb.setValue(100)

        self.overridesGridLayout.addWidget(self.feed_ov_sb, 0, 2, 1, 1)

        self.cur_feed_l = QLabel(self.jog_tab)
        self.cur_feed_l.setObjectName(u"cur_feed_l")
        self.cur_feed_l.setMinimumSize(QSize(60, 0))
        self.cur_feed_l.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.overridesGridLayout.addWidget(self.cur_feed_l, 0, 3, 1, 1)

        self.spindle_ov_title_l = QLabel(self.jog_tab)
        self.spindle_ov_title_l.setObjectName(u"spindle_ov_title_l")

        self.overridesGridLayout.addWidget(self.spindle_ov_title_l, 1, 0, 1, 1)

        self.spindle_ov_sl = QSlider(self.jog_tab)
        self.spindle_ov_sl.setObjectName(u"spindle_ov_sl")
        self.spindle_ov_sl.setMinimumSize(QSize(100, 0))
        self.spindle_ov_sl.setMinimum(10)
        self.spindle_ov_sl.setMaximum(200)
        self.spindle_ov_sl.setPageStep(10)
        self.spindle_ov_sl.setValue(100)
        self.spindle_ov_sl.setOrientation(Qt.Orientation.Horizontal)
        self.spindle_ov_sl.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.spindle_ov_sl.setTickInterval(10)

        self.overridesGridLayout.addWidget(self.spindle_ov_sl, 1, 1, 1, 1)

        self.spindle_ov_sb = SaturatingSpinBox(self.jog_tab)
        self.spindle_ov_sb.setObjectName(u"spindle_ov_sb")
        self.spindle_ov_sb.setMinimumSize(QSize(0, 23))
        self.spindle_ov_sb.setKeyboardTracking(False)
        self.spindle_ov_sb.setMinimum(10)
        self.spindle_ov_sb.setMaximum(200)
        self.spindle_ov_sb.setSingleStep(1)
        self.spindle_ov_sb.setValue(100)

        self.overridesGridLayout.addWidget(self.spindle_ov_sb, 1, 2, 1, 1)

        self.cur_spindle_l = QLabel(self.jog_tab)
        self.cur_spindle_l.setObjectName(u"cur_spindle_l")
        self.cur_spindle_l.setMinimumSize(QSize(60, 0))
        self.cur_spindle_l.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.overridesGridLayout.addWidget(self.cur_spindle_l, 1, 3, 1, 1)

        self.rapid_ov_title_l = QLabel(self.jog_tab)
        self.rapid_ov_title_l.setObjectName(u"rapid_ov_title_l")

        self.overridesGridLayout.addWidget(self.rapid_ov_title_l, 2, 0, 1, 1)

        self.rapid_ov_sl = QSlider(self.jog_tab)
        self.rapid_ov_sl.setObjectName(u"rapid_ov_sl")
        self.rapid_ov_sl.setMinimumSize(QSize(100, 0))
        self.rapid_ov_sl.setMinimum(0)
        self.rapid_ov_sl.setMaximum(2)
        self.rapid_ov_sl.setPageStep(1)
        self.rapid_ov_sl.setValue(2)
        self.rapid_ov_sl.setOrientation(Qt.Orientation.Horizontal)
        self.rapid_ov_sl.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.rapid_ov_sl.setTickInterval(1)

        self.overridesGridLayout.addWidget(self.rapid_ov_sl, 2, 1, 1, 1)

        self.rapid_ov_l = QLabel(self.jog_tab)
        self.rapid_ov_l.setObjectName(u"rapid_ov_l")
        self.rapid_ov_l.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)

        self.overridesGridLayout.addWidget(self.rapid_ov_l, 2, 2, 1, 1)


        self.verticalLayout_18.addLayout(self.overridesGridLayout)

        self.verticalSpacer_7 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_18.addItem(self.verticalSpacer_7)


        self.horizontalLayout_19.addLayout(self.verticalLayout_18)

        self.jog_probe_tab_widget.addTab(self.jog_tab, "")
        self.probe_terminal_tab = QWidget()
        self.probe_terminal_tab.setObjectName(u"probe_terminal_tab")
        self.verticalLayout_17 = QVBoxLayout(self.probe_terminal_tab)
        self.verticalLayout_17.setObjectName(u"verticalLayout_17")
        self.probeABLGridLayout = QGridLayout()
        self.probeABLGridLayout.setObjectName(u"probeABLGridLayout")
        self.probeABLGridLayout.setContentsMargins(0, 0, 0, 0)
        self.probe_pb = QPushButton(self.probe_terminal_tab)
        self.probe_pb.setObjectName(u"probe_pb")
        sizePolicy7.setHeightForWidth(self.probe_pb.sizePolicy().hasHeightForWidth())
        self.probe_pb.setSizePolicy(sizePolicy7)
        self.probe_pb.setMinimumSize(QSize(0, 20))
        self.probe_pb.setMaximumSize(QSize(16777215, 23))

        self.probeABLGridLayout.addWidget(self.probe_pb, 0, 0, 1, 1)

        self.get_bbox_pb = QPushButton(self.probe_terminal_tab)
        self.get_bbox_pb.setObjectName(u"get_bbox_pb")
        sizePolicy7.setHeightForWidth(self.get_bbox_pb.sizePolicy().hasHeightForWidth())
        self.get_bbox_pb.setSizePolicy(sizePolicy7)
        self.get_bbox_pb.setMinimumSize(QSize(0, 20))
        self.get_bbox_pb.setMaximumSize(QSize(16777215, 23))
        self.get_bbox_pb.setFont(font)

        self.probeABLGridLayout.addWidget(self.get_bbox_pb, 0, 2, 1, 1)

        self.horizontalLayout_11 = QHBoxLayout()
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.ABL_pb = QPushButton(self.probe_terminal_tab)
        self.ABL_pb.setObjectName(u"ABL_pb")
        sizePolicy7.setHeightForWidth(self.ABL_pb.sizePolicy().hasHeightForWidth())
        self.ABL_pb.setSizePolicy(sizePolicy7)
        self.ABL_pb.setMinimumSize(QSize(0, 20))
        self.ABL_pb.setMaximumSize(QSize(16777215, 23))
        self.ABL_pb.setFont(font)

        self.horizontalLayout_11.addWidget(self.ABL_pb)

        self.abl_active_chb = QCheckBox(self.probe_terminal_tab)
        self.abl_active_chb.setObjectName(u"abl_active_chb")
        sizePolicy9 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding)
        sizePolicy9.setHorizontalStretch(0)
        sizePolicy9.setVerticalStretch(0)
        sizePolicy9.setHeightForWidth(self.abl_active_chb.sizePolicy().hasHeightForWidth())
        self.abl_active_chb.setSizePolicy(sizePolicy9)
        self.abl_active_chb.setMinimumSize(QSize(0, 20))
        self.abl_active_chb.setMaximumSize(QSize(16777215, 23))
        self.abl_active_chb.setChecked(True)

        self.horizontalLayout_11.addWidget(self.abl_active_chb)


        self.probeABLGridLayout.addLayout(self.horizontalLayout_11, 0, 1, 1, 1)


        self.verticalLayout_17.addLayout(self.probeABLGridLayout)

        self.line_3 = QFrame(self.probe_terminal_tab)
        self.line_3.setObjectName(u"line_3")
        self.line_3.setFrameShape(QFrame.Shape.HLine)
        self.line_3.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_17.addWidget(self.line_3)

        self.stepsGridLayout = QGridLayout()
        self.stepsGridLayout.setObjectName(u"stepsGridLayout")
        self.stepsGridLayout.setVerticalSpacing(0)
        self.min_l = QLabel(self.probe_terminal_tab)
        self.min_l.setObjectName(u"min_l")
        sizePolicy10 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.MinimumExpanding)
        sizePolicy10.setHorizontalStretch(0)
        sizePolicy10.setVerticalStretch(0)
        sizePolicy10.setHeightForWidth(self.min_l.sizePolicy().hasHeightForWidth())
        self.min_l.setSizePolicy(sizePolicy10)
        self.min_l.setMinimumSize(QSize(0, 20))
        self.min_l.setMaximumSize(QSize(16777215, 23))
        self.min_l.setFont(font)

        self.stepsGridLayout.addWidget(self.min_l, 0, 1, 1, 1)

        self.max_l = QLabel(self.probe_terminal_tab)
        self.max_l.setObjectName(u"max_l")
        sizePolicy10.setHeightForWidth(self.max_l.sizePolicy().hasHeightForWidth())
        self.max_l.setSizePolicy(sizePolicy10)
        self.max_l.setMinimumSize(QSize(0, 20))
        self.max_l.setMaximumSize(QSize(16777215, 23))
        self.max_l.setFont(font)

        self.stepsGridLayout.addWidget(self.max_l, 0, 2, 1, 1)

        self.step_l = QLabel(self.probe_terminal_tab)
        self.step_l.setObjectName(u"step_l")
        sizePolicy10.setHeightForWidth(self.step_l.sizePolicy().hasHeightForWidth())
        self.step_l.setSizePolicy(sizePolicy10)
        self.step_l.setMinimumSize(QSize(0, 20))
        self.step_l.setMaximumSize(QSize(16777215, 23))
        self.step_l.setFont(font)

        self.stepsGridLayout.addWidget(self.step_l, 0, 3, 1, 1)

        self.n_step_l = QLabel(self.probe_terminal_tab)
        self.n_step_l.setObjectName(u"n_step_l")
        sizePolicy10.setHeightForWidth(self.n_step_l.sizePolicy().hasHeightForWidth())
        self.n_step_l.setSizePolicy(sizePolicy10)
        self.n_step_l.setMinimumSize(QSize(0, 20))
        self.n_step_l.setMaximumSize(QSize(16777215, 23))
        self.n_step_l.setFont(font)

        self.stepsGridLayout.addWidget(self.n_step_l, 0, 4, 1, 1)

        self.x_l = QLabel(self.probe_terminal_tab)
        self.x_l.setObjectName(u"x_l")
        sizePolicy10.setHeightForWidth(self.x_l.sizePolicy().hasHeightForWidth())
        self.x_l.setSizePolicy(sizePolicy10)
        self.x_l.setMinimumSize(QSize(0, 20))
        self.x_l.setMaximumSize(QSize(16777215, 23))
        self.x_l.setFont(font)

        self.stepsGridLayout.addWidget(self.x_l, 1, 0, 1, 1)

        self.x_min_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.x_min_dsb.setObjectName(u"x_min_dsb")
        sizePolicy9.setHeightForWidth(self.x_min_dsb.sizePolicy().hasHeightForWidth())
        self.x_min_dsb.setSizePolicy(sizePolicy9)
        self.x_min_dsb.setMinimumSize(QSize(0, 20))
        self.x_min_dsb.setMaximumSize(QSize(16777215, 23))
        self.x_min_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.x_min_dsb.setMinimum(-1000.000000000000000)
        self.x_min_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.x_min_dsb, 1, 1, 1, 1)

        self.x_max_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.x_max_dsb.setObjectName(u"x_max_dsb")
        sizePolicy9.setHeightForWidth(self.x_max_dsb.sizePolicy().hasHeightForWidth())
        self.x_max_dsb.setSizePolicy(sizePolicy9)
        self.x_max_dsb.setMinimumSize(QSize(0, 20))
        self.x_max_dsb.setMaximumSize(QSize(16777215, 23))
        self.x_max_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.x_max_dsb.setMinimum(-1000.000000000000000)
        self.x_max_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.x_max_dsb, 1, 2, 1, 1)

        self.x_step_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.x_step_dsb.setObjectName(u"x_step_dsb")
        self.x_step_dsb.setEnabled(False)
        sizePolicy9.setHeightForWidth(self.x_step_dsb.sizePolicy().hasHeightForWidth())
        self.x_step_dsb.setSizePolicy(sizePolicy9)
        self.x_step_dsb.setMinimumSize(QSize(0, 20))
        self.x_step_dsb.setMaximumSize(QSize(16777215, 23))
        self.x_step_dsb.setReadOnly(True)
        self.x_step_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)

        self.stepsGridLayout.addWidget(self.x_step_dsb, 1, 3, 1, 1)

        self.x_num_step_sb = QSpinBox(self.probe_terminal_tab)
        self.x_num_step_sb.setObjectName(u"x_num_step_sb")
        sizePolicy9.setHeightForWidth(self.x_num_step_sb.sizePolicy().hasHeightForWidth())
        self.x_num_step_sb.setSizePolicy(sizePolicy9)
        self.x_num_step_sb.setMinimumSize(QSize(0, 20))
        self.x_num_step_sb.setMaximumSize(QSize(16777215, 23))
        self.x_num_step_sb.setMinimum(4)

        self.stepsGridLayout.addWidget(self.x_num_step_sb, 1, 4, 1, 1)

        self.y_l = QLabel(self.probe_terminal_tab)
        self.y_l.setObjectName(u"y_l")
        sizePolicy10.setHeightForWidth(self.y_l.sizePolicy().hasHeightForWidth())
        self.y_l.setSizePolicy(sizePolicy10)
        self.y_l.setMinimumSize(QSize(0, 20))
        self.y_l.setMaximumSize(QSize(16777215, 23))
        self.y_l.setFont(font)

        self.stepsGridLayout.addWidget(self.y_l, 2, 0, 1, 1)

        self.y_min_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.y_min_dsb.setObjectName(u"y_min_dsb")
        sizePolicy9.setHeightForWidth(self.y_min_dsb.sizePolicy().hasHeightForWidth())
        self.y_min_dsb.setSizePolicy(sizePolicy9)
        self.y_min_dsb.setMinimumSize(QSize(0, 20))
        self.y_min_dsb.setMaximumSize(QSize(16777215, 23))
        self.y_min_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.y_min_dsb.setMinimum(-1000.000000000000000)
        self.y_min_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.y_min_dsb, 2, 1, 1, 1)

        self.y_max_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.y_max_dsb.setObjectName(u"y_max_dsb")
        sizePolicy9.setHeightForWidth(self.y_max_dsb.sizePolicy().hasHeightForWidth())
        self.y_max_dsb.setSizePolicy(sizePolicy9)
        self.y_max_dsb.setMinimumSize(QSize(0, 20))
        self.y_max_dsb.setMaximumSize(QSize(16777215, 23))
        self.y_max_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.y_max_dsb.setMinimum(-1000.000000000000000)
        self.y_max_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.y_max_dsb, 2, 2, 1, 1)

        self.y_step_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.y_step_dsb.setObjectName(u"y_step_dsb")
        self.y_step_dsb.setEnabled(False)
        sizePolicy9.setHeightForWidth(self.y_step_dsb.sizePolicy().hasHeightForWidth())
        self.y_step_dsb.setSizePolicy(sizePolicy9)
        self.y_step_dsb.setMinimumSize(QSize(0, 20))
        self.y_step_dsb.setMaximumSize(QSize(16777215, 23))
        self.y_step_dsb.setReadOnly(True)
        self.y_step_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)

        self.stepsGridLayout.addWidget(self.y_step_dsb, 2, 3, 1, 1)

        self.y_num_step_sb = QSpinBox(self.probe_terminal_tab)
        self.y_num_step_sb.setObjectName(u"y_num_step_sb")
        sizePolicy9.setHeightForWidth(self.y_num_step_sb.sizePolicy().hasHeightForWidth())
        self.y_num_step_sb.setSizePolicy(sizePolicy9)
        self.y_num_step_sb.setMinimumSize(QSize(0, 20))
        self.y_num_step_sb.setMaximumSize(QSize(16777215, 23))
        self.y_num_step_sb.setMinimum(4)

        self.stepsGridLayout.addWidget(self.y_num_step_sb, 2, 4, 1, 1)

        self.z_l = QLabel(self.probe_terminal_tab)
        self.z_l.setObjectName(u"z_l")
        sizePolicy10.setHeightForWidth(self.z_l.sizePolicy().hasHeightForWidth())
        self.z_l.setSizePolicy(sizePolicy10)
        self.z_l.setMinimumSize(QSize(0, 20))
        self.z_l.setMaximumSize(QSize(16777215, 23))
        self.z_l.setFont(font)

        self.stepsGridLayout.addWidget(self.z_l, 3, 0, 1, 1)

        self.z_min_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.z_min_dsb.setObjectName(u"z_min_dsb")
        sizePolicy9.setHeightForWidth(self.z_min_dsb.sizePolicy().hasHeightForWidth())
        self.z_min_dsb.setSizePolicy(sizePolicy9)
        self.z_min_dsb.setMinimumSize(QSize(0, 20))
        self.z_min_dsb.setMaximumSize(QSize(16777215, 23))
        self.z_min_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.z_min_dsb.setMinimum(-1000.000000000000000)
        self.z_min_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.z_min_dsb, 3, 1, 1, 1)

        self.z_max_dsb = QDoubleSpinBox(self.probe_terminal_tab)
        self.z_max_dsb.setObjectName(u"z_max_dsb")
        sizePolicy9.setHeightForWidth(self.z_max_dsb.sizePolicy().hasHeightForWidth())
        self.z_max_dsb.setSizePolicy(sizePolicy9)
        self.z_max_dsb.setMinimumSize(QSize(0, 20))
        self.z_max_dsb.setMaximumSize(QSize(16777215, 23))
        self.z_max_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.z_max_dsb.setMinimum(-1000.000000000000000)
        self.z_max_dsb.setMaximum(1000.000000000000000)

        self.stepsGridLayout.addWidget(self.z_max_dsb, 3, 2, 1, 1)


        self.verticalLayout_17.addLayout(self.stepsGridLayout)

        self.line_4 = QFrame(self.probe_terminal_tab)
        self.line_4.setObjectName(u"line_4")
        self.line_4.setFrameShape(QFrame.Shape.HLine)
        self.line_4.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_17.addWidget(self.line_4)

        self.serial_te = QTextEdit(self.probe_terminal_tab)
        self.serial_te.setObjectName(u"serial_te")
        self.serial_te.setEnabled(True)
        sizePolicy11 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.MinimumExpanding)
        sizePolicy11.setHorizontalStretch(0)
        sizePolicy11.setVerticalStretch(0)
        sizePolicy11.setHeightForWidth(self.serial_te.sizePolicy().hasHeightForWidth())
        self.serial_te.setSizePolicy(sizePolicy11)
        self.serial_te.setMinimumSize(QSize(0, 40))
        self.serial_te.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.serial_te.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)

        self.verticalLayout_17.addWidget(self.serial_te)

        self.serial_send_layout = QHBoxLayout()
        self.serial_send_layout.setObjectName(u"serial_send_layout")
        self.send_cb = ComboBoxFilterEnter(self.probe_terminal_tab)
        self.send_cb.setObjectName(u"send_cb")
        sizePolicy2.setHeightForWidth(self.send_cb.sizePolicy().hasHeightForWidth())
        self.send_cb.setSizePolicy(sizePolicy2)
        self.send_cb.setAutoFillBackground(True)
        self.send_cb.setEditable(True)

        self.serial_send_layout.addWidget(self.send_cb)

        self.send_pb = QPushButton(self.probe_terminal_tab)
        self.send_pb.setObjectName(u"send_pb")
        sizePolicy12 = QSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)
        sizePolicy12.setHorizontalStretch(0)
        sizePolicy12.setVerticalStretch(0)
        sizePolicy12.setHeightForWidth(self.send_pb.sizePolicy().hasHeightForWidth())
        self.send_pb.setSizePolicy(sizePolicy12)
        self.send_pb.setFont(font)

        self.serial_send_layout.addWidget(self.send_pb)

        self.clear_terminal_pb = QPushButton(self.probe_terminal_tab)
        self.clear_terminal_pb.setObjectName(u"clear_terminal_pb")
        self.clear_terminal_pb.setEnabled(True)
        sizePolicy3.setHeightForWidth(self.clear_terminal_pb.sizePolicy().hasHeightForWidth())
        self.clear_terminal_pb.setSizePolicy(sizePolicy3)
        self.clear_terminal_pb.setFont(font)

        self.serial_send_layout.addWidget(self.clear_terminal_pb)


        self.verticalLayout_17.addLayout(self.serial_send_layout)

        self.jog_probe_tab_widget.addTab(self.probe_terminal_tab, "")

        self.terminalVerticalLayout.addWidget(self.jog_probe_tab_widget)


        self.controlsVerticalLayout.addLayout(self.terminalVerticalLayout)


        self.verticalLayout_10.addLayout(self.controlsVerticalLayout)

        self.ctrl_tab_widget.addTab(self.sender_tab, "")

        self.horizontalLayout_4.addWidget(self.ctrl_tab_widget)

        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.controlCanvasWidget = VispyCanvas(self.control_tab)
        self.controlCanvasWidget.setObjectName(u"controlCanvasWidget")
        sizePolicy.setHeightForWidth(self.controlCanvasWidget.sizePolicy().hasHeightForWidth())
        self.controlCanvasWidget.setSizePolicy(sizePolicy)

        self.verticalLayout.addWidget(self.controlCanvasWidget)

        self.horizontalLayout_22 = QHBoxLayout()
        self.horizontalLayout_22.setObjectName(u"horizontalLayout_22")
        self.progress_bar = QProgressBar(self.control_tab)
        self.progress_bar.setObjectName(u"progress_bar")
        self.progress_bar.setValue(0)

        self.horizontalLayout_22.addWidget(self.progress_bar)

        self.probe_led_la = QLedLabel(self.control_tab)
        self.probe_led_la.setObjectName(u"probe_led_la")
        sizePolicy3.setHeightForWidth(self.probe_led_la.sizePolicy().hasHeightForWidth())
        self.probe_led_la.setSizePolicy(sizePolicy3)
        self.probe_led_la.setMinimumSize(QSize(30, 30))

        self.horizontalLayout_22.addWidget(self.probe_led_la)

        self.abl_led_la = QLedLabel(self.control_tab)
        self.abl_led_la.setObjectName(u"abl_led_la")
        sizePolicy3.setHeightForWidth(self.abl_led_la.sizePolicy().hasHeightForWidth())
        self.abl_led_la.setSizePolicy(sizePolicy3)
        self.abl_led_la.setMinimumSize(QSize(30, 30))

        self.horizontalLayout_22.addWidget(self.abl_led_la)

        self.apply_alignment_tb_2 = QToolButton(self.control_tab)
        self.apply_alignment_tb_2.setObjectName(u"apply_alignment_tb_2")
        self.apply_alignment_tb_2.setMinimumSize(QSize(30, 30))
        icon13 = QIcon()
        icon13.addFile(u":/resources/resources/icons/apply-align.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon13.addFile(u":/resources/resources/icons/alignment-applied.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        self.apply_alignment_tb_2.setIcon(icon13)
        self.apply_alignment_tb_2.setCheckable(True)
        self.apply_alignment_tb_2.setIconSize(QSize(24, 24))

        self.horizontalLayout_22.addWidget(self.apply_alignment_tb_2)


        self.verticalLayout.addLayout(self.horizontalLayout_22)


        self.horizontalLayout_4.addLayout(self.verticalLayout)

        self.horizontalLayout_4.setStretch(1, 10)

        self.horizontalLayout_5.addLayout(self.horizontalLayout_4)

        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setSpacing(6)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.soft_reset_tb = QToolButton(self.control_tab)
        self.soft_reset_tb.setObjectName(u"soft_reset_tb")
        sizePolicy6.setHeightForWidth(self.soft_reset_tb.sizePolicy().hasHeightForWidth())
        self.soft_reset_tb.setSizePolicy(sizePolicy6)
        self.soft_reset_tb.setMinimumSize(QSize(120, 25))
        self.soft_reset_tb.setMaximumSize(QSize(120, 16777215))
        icon14 = QIcon()
        icon14.addFile(u":/resources/resources/icons/soft-reset.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon14.addFile(u":/resources/resources/icons/soft-reset.svg", QSize(), QIcon.Mode.Normal, QIcon.State.On)
        icon14.addFile(u":/resources/resources/icons/soft-reset.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon14.addFile(u":/resources/resources/icons/soft-reset.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.soft_reset_tb.setIcon(icon14)
        self.soft_reset_tb.setIconSize(QSize(64, 64))
        self.soft_reset_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.soft_reset_tb)

        self.status_l = QLabel(self.control_tab)
        self.status_l.setObjectName(u"status_l")
        sizePolicy6.setHeightForWidth(self.status_l.sizePolicy().hasHeightForWidth())
        self.status_l.setSizePolicy(sizePolicy6)
        self.status_l.setMinimumSize(QSize(120, 50))
        self.status_l.setMaximumSize(QSize(120, 16777215))
        font2 = QFont()
        font2.setPointSize(10)
        font2.setBold(True)
        self.status_l.setFont(font2)
        self.status_l.setFrameShape(QFrame.Shape.NoFrame)
        self.status_l.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_l.setWordWrap(True)

        self.verticalLayout_3.addWidget(self.status_l)

        self.connection_box = QGroupBox(self.control_tab)
        self.connection_box.setObjectName(u"connection_box")
        sizePolicy3.setHeightForWidth(self.connection_box.sizePolicy().hasHeightForWidth())
        self.connection_box.setSizePolicy(sizePolicy3)
        self.connection_box.setMinimumSize(QSize(120, 0))
        self.connection_box.setMaximumSize(QSize(120, 16777215))
        self.connection_layout = QVBoxLayout(self.connection_box)
        self.connection_layout.setSpacing(4)
        self.connection_layout.setObjectName(u"connection_layout")
        self.connection_layout.setContentsMargins(0, 2, 0, 2)
        self.serial_ports_cb = ComboBoxElideLeft(self.connection_box)
        self.serial_ports_cb.setObjectName(u"serial_ports_cb")
        sizePolicy2.setHeightForWidth(self.serial_ports_cb.sizePolicy().hasHeightForWidth())
        self.serial_ports_cb.setSizePolicy(sizePolicy2)
        self.serial_ports_cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.serial_ports_cb.setMinimumContentsLength(6)

        self.connection_layout.addWidget(self.serial_ports_cb)

        self.serial_baud_cb = QComboBox(self.connection_box)
        self.serial_baud_cb.setObjectName(u"serial_baud_cb")
        sizePolicy2.setHeightForWidth(self.serial_baud_cb.sizePolicy().hasHeightForWidth())
        self.serial_baud_cb.setSizePolicy(sizePolicy2)
        self.serial_baud_cb.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        self.serial_baud_cb.setMinimumContentsLength(5)

        self.connection_layout.addWidget(self.serial_baud_cb)

        self.refresh_pb = QPushButton(self.connection_box)
        self.refresh_pb.setObjectName(u"refresh_pb")
        sizePolicy2.setHeightForWidth(self.refresh_pb.sizePolicy().hasHeightForWidth())
        self.refresh_pb.setSizePolicy(sizePolicy2)
        self.refresh_pb.setFont(font)
        self.refresh_pb.setCheckable(False)

        self.connection_layout.addWidget(self.refresh_pb)

        self.connect_pb = QPushButton(self.connection_box)
        self.connect_pb.setObjectName(u"connect_pb")
        sizePolicy2.setHeightForWidth(self.connect_pb.sizePolicy().hasHeightForWidth())
        self.connect_pb.setSizePolicy(sizePolicy2)
        self.connect_pb.setFont(font)

        self.connection_layout.addWidget(self.connect_pb)


        self.verticalLayout_3.addWidget(self.connection_box)

        self.unlock_tb = MachineToolButton(self.control_tab)
        self.unlock_tb.setObjectName(u"unlock_tb")
        sizePolicy6.setHeightForWidth(self.unlock_tb.sizePolicy().hasHeightForWidth())
        self.unlock_tb.setSizePolicy(sizePolicy6)
        self.unlock_tb.setMinimumSize(QSize(120, 52))
        self.unlock_tb.setMaximumSize(QSize(120, 16777215))
        icon15 = QIcon()
        icon15.addFile(u":/resources/resources/icons/unlock-padlock.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon15.addFile(u":/resources/resources/icons/unlock-padlock.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon15.addFile(u":/resources/resources/icons/unlock-padlock.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.unlock_tb.setIcon(icon15)
        self.unlock_tb.setIconSize(QSize(64, 64))
        self.unlock_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.unlock_tb)

        self.homing_tb = MachineToolButton(self.control_tab)
        self.homing_tb.setObjectName(u"homing_tb")
        sizePolicy6.setHeightForWidth(self.homing_tb.sizePolicy().hasHeightForWidth())
        self.homing_tb.setSizePolicy(sizePolicy6)
        self.homing_tb.setMinimumSize(QSize(120, 52))
        self.homing_tb.setMaximumSize(QSize(120, 16777215))
        icon16 = QIcon()
        icon16.addFile(u":/resources/resources/icons/home.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon16.addFile(u":/resources/resources/icons/home.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon16.addFile(u":/resources/resources/icons/home.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.homing_tb.setIcon(icon16)
        self.homing_tb.setIconSize(QSize(64, 64))
        self.homing_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.homing_tb)

        self.play_tb = MachineToolButton(self.control_tab)
        self.play_tb.setObjectName(u"play_tb")
        sizePolicy6.setHeightForWidth(self.play_tb.sizePolicy().hasHeightForWidth())
        self.play_tb.setSizePolicy(sizePolicy6)
        self.play_tb.setMinimumSize(QSize(120, 52))
        self.play_tb.setMaximumSize(QSize(120, 16777215))
        icon17 = QIcon()
        icon17.addFile(u":/resources/resources/icons/play-button-arrowhead.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon17.addFile(u":/resources/resources/icons/play-button-arrowhead.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon17.addFile(u":/resources/resources/icons/play-button-arrowhead.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.play_tb.setIcon(icon17)
        self.play_tb.setIconSize(QSize(64, 64))
        self.play_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.play_tb)

        self.pause_resume_tb = MachineToolButton(self.control_tab)
        self.pause_resume_tb.setObjectName(u"pause_resume_tb")
        sizePolicy6.setHeightForWidth(self.pause_resume_tb.sizePolicy().hasHeightForWidth())
        self.pause_resume_tb.setSizePolicy(sizePolicy6)
        self.pause_resume_tb.setMinimumSize(QSize(120, 52))
        self.pause_resume_tb.setMaximumSize(QSize(120, 16777215))
        icon18 = QIcon()
        icon18.addFile(u":/resources/resources/icons/pause-multimedia-big-gross-symbol-lines.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon18.addFile(u":/resources/resources/icons/pause-multimedia-big-gross-symbol-lines.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon18.addFile(u":/resources/resources/icons/pause-multimedia-big-gross-symbol-lines.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.pause_resume_tb.setIcon(icon18)
        self.pause_resume_tb.setIconSize(QSize(64, 64))
        self.pause_resume_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.pause_resume_tb)

        self.stop_tb = MachineToolButton(self.control_tab)
        self.stop_tb.setObjectName(u"stop_tb")
        sizePolicy6.setHeightForWidth(self.stop_tb.sizePolicy().hasHeightForWidth())
        self.stop_tb.setSizePolicy(sizePolicy6)
        self.stop_tb.setMinimumSize(QSize(120, 52))
        self.stop_tb.setMaximumSize(QSize(120, 16777215))
        icon19 = QIcon()
        icon19.addFile(u":/resources/resources/icons/stop-button-rounded-square.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon19.addFile(u":/resources/resources/icons/stop-button-rounded-square.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon19.addFile(u":/resources/resources/icons/stop-button-rounded-square.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.stop_tb.setIcon(icon19)
        self.stop_tb.setIconSize(QSize(64, 64))
        self.stop_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.stop_tb)

        self.tool_change_tb = MachineToolButton(self.control_tab)
        self.tool_change_tb.setObjectName(u"tool_change_tb")
        sizePolicy6.setHeightForWidth(self.tool_change_tb.sizePolicy().hasHeightForWidth())
        self.tool_change_tb.setSizePolicy(sizePolicy6)
        self.tool_change_tb.setMinimumSize(QSize(120, 52))
        self.tool_change_tb.setMaximumSize(QSize(120, 16777215))
        icon20 = QIcon()
        icon20.addFile(u":/resources/resources/icons/tool-change.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        icon20.addFile(u":/resources/resources/icons/tool-change.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.Off)
        icon20.addFile(u":/resources/resources/icons/tool-change.svg", QSize(), QIcon.Mode.Disabled, QIcon.State.On)
        self.tool_change_tb.setIcon(icon20)
        self.tool_change_tb.setIconSize(QSize(72, 72))
        self.tool_change_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.verticalLayout_3.addWidget(self.tool_change_tb)


        self.horizontalLayout_5.addLayout(self.verticalLayout_3)

        self.main_tab_widget.addTab(self.control_tab, "")
        self.align_tab = QWidget()
        self.align_tab.setObjectName(u"align_tab")
        self.align_tab.setFont(font)
        self.horizontalLayout_7 = QHBoxLayout(self.align_tab)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.horizontalLayout_17 = QHBoxLayout()
        self.horizontalLayout_17.setObjectName(u"horizontalLayout_17")
        self.horizontalLayout_18 = QHBoxLayout()
        self.horizontalLayout_18.setObjectName(u"horizontalLayout_18")
        self.verticalLayout_14 = QVBoxLayout()
        self.verticalLayout_14.setObjectName(u"verticalLayout_14")
        self.frame = QFrame(self.align_tab)
        self.frame.setObjectName(u"frame")
        self.frame.setFrameShape(QFrame.Shape.NoFrame)
        self.verticalLayout_13 = QVBoxLayout(self.frame)
        self.verticalLayout_13.setObjectName(u"verticalLayout_13")
        self.camera_la = QCameraLabel(self.frame)
        self.camera_la.setObjectName(u"camera_la")
        sizePolicy13 = QSizePolicy(QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Expanding)
        sizePolicy13.setHorizontalStretch(0)
        sizePolicy13.setVerticalStretch(0)
        sizePolicy13.setHeightForWidth(self.camera_la.sizePolicy().hasHeightForWidth())
        self.camera_la.setSizePolicy(sizePolicy13)
        self.camera_la.setMinimumSize(QSize(200, 150))
        self.camera_la.setMaximumSize(QSize(480, 480))

        self.verticalLayout_13.addWidget(self.camera_la)

        self.gridLayout_28 = QGridLayout()
        self.gridLayout_28.setObjectName(u"gridLayout_28")
        self.tool_or_camera_tb = QToolButton(self.frame)
        self.tool_or_camera_tb.setObjectName(u"tool_or_camera_tb")
        self.tool_or_camera_tb.setCheckable(True)
        self.tool_or_camera_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.gridLayout_28.addWidget(self.tool_or_camera_tb, 2, 1, 1, 1)

        self.camera_list_cb = QComboBox(self.frame)
        self.camera_list_cb.setObjectName(u"camera_list_cb")

        self.gridLayout_28.addWidget(self.camera_list_cb, 0, 1, 1, 1)

        self.label_16 = QLabel(self.frame)
        self.label_16.setObjectName(u"label_16")

        self.gridLayout_28.addWidget(self.label_16, 0, 0, 1, 1)

        self.camera_zoom_la = QLabel(self.frame)
        self.camera_zoom_la.setObjectName(u"camera_zoom_la")

        self.gridLayout_28.addWidget(self.camera_zoom_la, 1, 0, 1, 1)

        self.camera_list_pb = QToolButton(self.frame)
        self.camera_list_pb.setObjectName(u"camera_list_pb")
        icon21 = QIcon()
        icon21.addFile(u":/resources/resources/icons/refresh.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.camera_list_pb.setIcon(icon21)

        self.gridLayout_28.addWidget(self.camera_list_pb, 0, 2, 1, 1)

        self.camera_zoom_cb = QComboBox(self.frame)
        self.camera_zoom_cb.setObjectName(u"camera_zoom_cb")

        self.gridLayout_28.addWidget(self.camera_zoom_cb, 1, 1, 1, 1)


        self.verticalLayout_13.addLayout(self.gridLayout_28)


        self.verticalLayout_14.addWidget(self.frame)

        self.verticalSpacer_3 = QSpacerItem(20, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_14.addItem(self.verticalSpacer_3)

        self.frame_2 = QFrame(self.align_tab)
        self.frame_2.setObjectName(u"frame_2")
        self.frame_2.setFrameShape(QFrame.Shape.NoFrame)
        self.frame_2.setLineWidth(1)
        self.frame_2.setMidLineWidth(1)
        self.horizontalLayout_23 = QHBoxLayout(self.frame_2)
        self.horizontalLayout_23.setObjectName(u"horizontalLayout_23")
        self.gridLayoutDirections_2 = QGridLayout()
        self.gridLayoutDirections_2.setObjectName(u"gridLayoutDirections_2")
        self.gridLayoutDirections_2.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayoutDirections_2.setContentsMargins(0, 0, 0, 0)
        self.jog_layout_2 = QGridLayout()
        self.jog_layout_2.setObjectName(u"jog_layout_2")
        self.gridLayout_23 = QGridLayout()
        self.gridLayout_23.setObjectName(u"gridLayout_23")
        self.gridLayout_23.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.z_plus_pb_2 = QPushButton(self.frame_2)
        self.z_plus_pb_2.setObjectName(u"z_plus_pb_2")
        sizePolicy3.setHeightForWidth(self.z_plus_pb_2.sizePolicy().hasHeightForWidth())
        self.z_plus_pb_2.setSizePolicy(sizePolicy3)
        self.z_plus_pb_2.setMinimumSize(QSize(0, 24))
        self.z_plus_pb_2.setMaximumSize(QSize(100, 16777215))
        self.z_plus_pb_2.setIcon(icon4)

        self.gridLayout_23.addWidget(self.z_plus_pb_2, 0, 0, 1, 1)

        self.z_minus_pb_2 = QPushButton(self.frame_2)
        self.z_minus_pb_2.setObjectName(u"z_minus_pb_2")
        sizePolicy3.setHeightForWidth(self.z_minus_pb_2.sizePolicy().hasHeightForWidth())
        self.z_minus_pb_2.setSizePolicy(sizePolicy3)
        self.z_minus_pb_2.setMinimumSize(QSize(0, 24))
        self.z_minus_pb_2.setMaximumSize(QSize(100, 16777215))
        self.z_minus_pb_2.setIcon(icon5)

        self.gridLayout_23.addWidget(self.z_minus_pb_2, 1, 0, 1, 1)


        self.jog_layout_2.addLayout(self.gridLayout_23, 2, 0, 1, 1)

        self.gridLayoutDirections_5 = QGridLayout()
        self.gridLayoutDirections_5.setObjectName(u"gridLayoutDirections_5")
        self.gridLayoutDirections_5.setContentsMargins(0, 0, 0, 0)
        self.x_minus_y_plus_pb_2 = QToolButton(self.frame_2)
        self.x_minus_y_plus_pb_2.setObjectName(u"x_minus_y_plus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_minus_y_plus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_minus_y_plus_pb_2.setSizePolicy(sizePolicy3)
        self.x_minus_y_plus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_minus_y_plus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_minus_y_plus_pb_2.setIcon(icon6)

        self.gridLayoutDirections_5.addWidget(self.x_minus_y_plus_pb_2, 0, 0, 1, 1)

        self.x_plus_y_minus_pb_2 = QToolButton(self.frame_2)
        self.x_plus_y_minus_pb_2.setObjectName(u"x_plus_y_minus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_plus_y_minus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_plus_y_minus_pb_2.setSizePolicy(sizePolicy3)
        self.x_plus_y_minus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_plus_y_minus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_plus_y_minus_pb_2.setIcon(icon7)

        self.gridLayoutDirections_5.addWidget(self.x_plus_y_minus_pb_2, 2, 2, 1, 1)

        self.x_minus_pb_2 = QToolButton(self.frame_2)
        self.x_minus_pb_2.setObjectName(u"x_minus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_minus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_minus_pb_2.setSizePolicy(sizePolicy3)
        self.x_minus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_minus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_minus_pb_2.setIcon(icon8)

        self.gridLayoutDirections_5.addWidget(self.x_minus_pb_2, 1, 0, 1, 1)

        self.x_minus_y_minus_pb_2 = QToolButton(self.frame_2)
        self.x_minus_y_minus_pb_2.setObjectName(u"x_minus_y_minus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_minus_y_minus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_minus_y_minus_pb_2.setSizePolicy(sizePolicy3)
        self.x_minus_y_minus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_minus_y_minus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_minus_y_minus_pb_2.setIcon(icon9)

        self.gridLayoutDirections_5.addWidget(self.x_minus_y_minus_pb_2, 2, 0, 1, 1)

        self.y_plus_pb_2 = QToolButton(self.frame_2)
        self.y_plus_pb_2.setObjectName(u"y_plus_pb_2")
        sizePolicy3.setHeightForWidth(self.y_plus_pb_2.sizePolicy().hasHeightForWidth())
        self.y_plus_pb_2.setSizePolicy(sizePolicy3)
        self.y_plus_pb_2.setMinimumSize(QSize(0, 22))
        self.y_plus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.y_plus_pb_2.setIcon(icon4)

        self.gridLayoutDirections_5.addWidget(self.y_plus_pb_2, 0, 1, 1, 1)

        self.center_tb_2 = QToolButton(self.frame_2)
        self.center_tb_2.setObjectName(u"center_tb_2")
        sizePolicy3.setHeightForWidth(self.center_tb_2.sizePolicy().hasHeightForWidth())
        self.center_tb_2.setSizePolicy(sizePolicy3)
        self.center_tb_2.setMinimumSize(QSize(0, 22))
        self.center_tb_2.setMaximumSize(QSize(50, 16777215))
        self.center_tb_2.setIcon(icon10)

        self.gridLayoutDirections_5.addWidget(self.center_tb_2, 1, 1, 1, 1)

        self.y_minus_pb_2 = QToolButton(self.frame_2)
        self.y_minus_pb_2.setObjectName(u"y_minus_pb_2")
        sizePolicy3.setHeightForWidth(self.y_minus_pb_2.sizePolicy().hasHeightForWidth())
        self.y_minus_pb_2.setSizePolicy(sizePolicy3)
        self.y_minus_pb_2.setMinimumSize(QSize(0, 22))
        self.y_minus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.y_minus_pb_2.setIcon(icon5)

        self.gridLayoutDirections_5.addWidget(self.y_minus_pb_2, 2, 1, 1, 1)

        self.x_plus_y_plus_pb_2 = QToolButton(self.frame_2)
        self.x_plus_y_plus_pb_2.setObjectName(u"x_plus_y_plus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_plus_y_plus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_plus_y_plus_pb_2.setSizePolicy(sizePolicy3)
        self.x_plus_y_plus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_plus_y_plus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_plus_y_plus_pb_2.setIcon(icon11)

        self.gridLayoutDirections_5.addWidget(self.x_plus_y_plus_pb_2, 0, 2, 1, 1)

        self.x_plus_pb_2 = QToolButton(self.frame_2)
        self.x_plus_pb_2.setObjectName(u"x_plus_pb_2")
        sizePolicy3.setHeightForWidth(self.x_plus_pb_2.sizePolicy().hasHeightForWidth())
        self.x_plus_pb_2.setSizePolicy(sizePolicy3)
        self.x_plus_pb_2.setMinimumSize(QSize(0, 22))
        self.x_plus_pb_2.setMaximumSize(QSize(50, 16777215))
        self.x_plus_pb_2.setIcon(icon12)

        self.gridLayoutDirections_5.addWidget(self.x_plus_pb_2, 1, 2, 1, 1)


        self.jog_layout_2.addLayout(self.gridLayoutDirections_5, 0, 0, 1, 1)

        self.verticalLayout_19 = QVBoxLayout()
        self.verticalLayout_19.setObjectName(u"verticalLayout_19")
        self.horizontalLayout_26 = QHBoxLayout()
        self.horizontalLayout_26.setObjectName(u"horizontalLayout_26")
        self.horizontalLayout_26.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.z_jog_l_4 = QLabel(self.frame_2)
        self.z_jog_l_4.setObjectName(u"z_jog_l_4")
        sizePolicy3.setHeightForWidth(self.z_jog_l_4.sizePolicy().hasHeightForWidth())
        self.z_jog_l_4.setSizePolicy(sizePolicy3)
        self.z_jog_l_4.setMinimumSize(QSize(0, 20))
        self.z_jog_l_4.setMaximumSize(QSize(16777215, 23))
        self.z_jog_l_4.setFont(font)

        self.horizontalLayout_26.addWidget(self.z_jog_l_4)

        self.z_step_cb_2 = QComboBox(self.frame_2)
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.addItem("")
        self.z_step_cb_2.setObjectName(u"z_step_cb_2")
        sizePolicy3.setHeightForWidth(self.z_step_cb_2.sizePolicy().hasHeightForWidth())
        self.z_step_cb_2.setSizePolicy(sizePolicy3)
        self.z_step_cb_2.setMinimumSize(QSize(75, 20))
        self.z_step_cb_2.setMaximumSize(QSize(75, 16777215))
        self.z_step_cb_2.setFont(font)

        self.horizontalLayout_26.addWidget(self.z_step_cb_2)


        self.verticalLayout_19.addLayout(self.horizontalLayout_26)

        self.gridLayout_25 = QGridLayout()
        self.gridLayout_25.setObjectName(u"gridLayout_25")
        self.z_step_val_dsb_2 = QDoubleSpinBox(self.frame_2)
        self.z_step_val_dsb_2.setObjectName(u"z_step_val_dsb_2")
        self.z_step_val_dsb_2.setMinimumSize(QSize(70, 20))
        self.z_step_val_dsb_2.setMaximumSize(QSize(70, 16777215))
        self.z_step_val_dsb_2.setFont(font)
        self.z_step_val_dsb_2.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.z_step_val_dsb_2.setMinimum(0.010000000000000)
        self.z_step_val_dsb_2.setMaximum(1000.000000000000000)
        self.z_step_val_dsb_2.setSingleStep(0.100000000000000)
        self.z_step_val_dsb_2.setValue(0.100000000000000)

        self.gridLayout_25.addWidget(self.z_step_val_dsb_2, 1, 1, 1, 1)

        self.z_mul_10_pb_2 = QPushButton(self.frame_2)
        self.z_mul_10_pb_2.setObjectName(u"z_mul_10_pb_2")
        sizePolicy3.setHeightForWidth(self.z_mul_10_pb_2.sizePolicy().hasHeightForWidth())
        self.z_mul_10_pb_2.setSizePolicy(sizePolicy3)
        self.z_mul_10_pb_2.setMinimumSize(QSize(0, 23))
        self.z_mul_10_pb_2.setMaximumSize(QSize(50, 16777215))
        self.z_mul_10_pb_2.setFont(font1)
        self.z_mul_10_pb_2.setAutoRepeat(False)

        self.gridLayout_25.addWidget(self.z_mul_10_pb_2, 1, 2, 1, 1)

        self.z_div_10_pb_2 = QPushButton(self.frame_2)
        self.z_div_10_pb_2.setObjectName(u"z_div_10_pb_2")
        sizePolicy3.setHeightForWidth(self.z_div_10_pb_2.sizePolicy().hasHeightForWidth())
        self.z_div_10_pb_2.setSizePolicy(sizePolicy3)
        self.z_div_10_pb_2.setMinimumSize(QSize(0, 23))
        self.z_div_10_pb_2.setMaximumSize(QSize(50, 16777215))
        self.z_div_10_pb_2.setFont(font)
        self.z_div_10_pb_2.setAutoRepeat(False)

        self.gridLayout_25.addWidget(self.z_div_10_pb_2, 1, 0, 1, 1)

        self.z_minus_1_pb_2 = QPushButton(self.frame_2)
        self.z_minus_1_pb_2.setObjectName(u"z_minus_1_pb_2")
        sizePolicy3.setHeightForWidth(self.z_minus_1_pb_2.sizePolicy().hasHeightForWidth())
        self.z_minus_1_pb_2.setSizePolicy(sizePolicy3)
        self.z_minus_1_pb_2.setMinimumSize(QSize(70, 23))
        self.z_minus_1_pb_2.setMaximumSize(QSize(70, 16777215))
        self.z_minus_1_pb_2.setFont(font)
        self.z_minus_1_pb_2.setAutoRepeat(True)

        self.gridLayout_25.addWidget(self.z_minus_1_pb_2, 2, 1, 1, 1)

        self.z_plus_1_pb_2 = QPushButton(self.frame_2)
        self.z_plus_1_pb_2.setObjectName(u"z_plus_1_pb_2")
        sizePolicy3.setHeightForWidth(self.z_plus_1_pb_2.sizePolicy().hasHeightForWidth())
        self.z_plus_1_pb_2.setSizePolicy(sizePolicy3)
        self.z_plus_1_pb_2.setMinimumSize(QSize(70, 23))
        self.z_plus_1_pb_2.setMaximumSize(QSize(70, 16777215))
        self.z_plus_1_pb_2.setFont(font)
        self.z_plus_1_pb_2.setAutoRepeat(True)

        self.gridLayout_25.addWidget(self.z_plus_1_pb_2, 0, 1, 1, 1)


        self.verticalLayout_19.addLayout(self.gridLayout_25)


        self.jog_layout_2.addLayout(self.verticalLayout_19, 2, 1, 1, 1)

        self.verticalLayout_20 = QVBoxLayout()
        self.verticalLayout_20.setObjectName(u"verticalLayout_20")
        self.horizontalLayout_27 = QHBoxLayout()
        self.horizontalLayout_27.setObjectName(u"horizontalLayout_27")
        self.horizontalLayout_27.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.xy_jog_l_2 = QLabel(self.frame_2)
        self.xy_jog_l_2.setObjectName(u"xy_jog_l_2")
        sizePolicy3.setHeightForWidth(self.xy_jog_l_2.sizePolicy().hasHeightForWidth())
        self.xy_jog_l_2.setSizePolicy(sizePolicy3)
        self.xy_jog_l_2.setMinimumSize(QSize(0, 0))
        self.xy_jog_l_2.setMaximumSize(QSize(16777215, 23))

        self.horizontalLayout_27.addWidget(self.xy_jog_l_2)

        self.xy_step_cb_2 = QComboBox(self.frame_2)
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.addItem("")
        self.xy_step_cb_2.setObjectName(u"xy_step_cb_2")
        sizePolicy3.setHeightForWidth(self.xy_step_cb_2.sizePolicy().hasHeightForWidth())
        self.xy_step_cb_2.setSizePolicy(sizePolicy3)
        self.xy_step_cb_2.setMinimumSize(QSize(75, 0))
        self.xy_step_cb_2.setMaximumSize(QSize(75, 23))

        self.horizontalLayout_27.addWidget(self.xy_step_cb_2)


        self.verticalLayout_20.addLayout(self.horizontalLayout_27)

        self.gridLayout_29 = QGridLayout()
        self.gridLayout_29.setObjectName(u"gridLayout_29")
        self.xy_plus_1_pb_2 = QPushButton(self.frame_2)
        self.xy_plus_1_pb_2.setObjectName(u"xy_plus_1_pb_2")
        sizePolicy3.setHeightForWidth(self.xy_plus_1_pb_2.sizePolicy().hasHeightForWidth())
        self.xy_plus_1_pb_2.setSizePolicy(sizePolicy3)
        self.xy_plus_1_pb_2.setMinimumSize(QSize(70, 20))
        self.xy_plus_1_pb_2.setMaximumSize(QSize(70, 23))
        self.xy_plus_1_pb_2.setFont(font)
        self.xy_plus_1_pb_2.setAutoRepeat(True)

        self.gridLayout_29.addWidget(self.xy_plus_1_pb_2, 0, 1, 1, 1)

        self.xy_div_10_pb_2 = QPushButton(self.frame_2)
        self.xy_div_10_pb_2.setObjectName(u"xy_div_10_pb_2")
        sizePolicy3.setHeightForWidth(self.xy_div_10_pb_2.sizePolicy().hasHeightForWidth())
        self.xy_div_10_pb_2.setSizePolicy(sizePolicy3)
        self.xy_div_10_pb_2.setMinimumSize(QSize(50, 23))
        self.xy_div_10_pb_2.setMaximumSize(QSize(50, 23))
        self.xy_div_10_pb_2.setFont(font)
        self.xy_div_10_pb_2.setAutoRepeat(False)

        self.gridLayout_29.addWidget(self.xy_div_10_pb_2, 1, 0, 1, 1)

        self.xy_step_val_dsb_2 = QDoubleSpinBox(self.frame_2)
        self.xy_step_val_dsb_2.setObjectName(u"xy_step_val_dsb_2")
        sizePolicy3.setHeightForWidth(self.xy_step_val_dsb_2.sizePolicy().hasHeightForWidth())
        self.xy_step_val_dsb_2.setSizePolicy(sizePolicy3)
        self.xy_step_val_dsb_2.setMinimumSize(QSize(70, 23))
        self.xy_step_val_dsb_2.setMaximumSize(QSize(70, 23))
        self.xy_step_val_dsb_2.setFont(font)
        self.xy_step_val_dsb_2.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.xy_step_val_dsb_2.setMinimum(0.010000000000000)
        self.xy_step_val_dsb_2.setMaximum(1000.000000000000000)
        self.xy_step_val_dsb_2.setSingleStep(0.100000000000000)
        self.xy_step_val_dsb_2.setValue(0.100000000000000)

        self.gridLayout_29.addWidget(self.xy_step_val_dsb_2, 1, 1, 1, 1)

        self.xy_mul_10_pb_2 = QPushButton(self.frame_2)
        self.xy_mul_10_pb_2.setObjectName(u"xy_mul_10_pb_2")
        sizePolicy3.setHeightForWidth(self.xy_mul_10_pb_2.sizePolicy().hasHeightForWidth())
        self.xy_mul_10_pb_2.setSizePolicy(sizePolicy3)
        self.xy_mul_10_pb_2.setMinimumSize(QSize(50, 23))
        self.xy_mul_10_pb_2.setMaximumSize(QSize(50, 23))
        self.xy_mul_10_pb_2.setFont(font1)
        self.xy_mul_10_pb_2.setAutoRepeat(False)

        self.gridLayout_29.addWidget(self.xy_mul_10_pb_2, 1, 2, 1, 1)

        self.xy_minus_1_pb_2 = QPushButton(self.frame_2)
        self.xy_minus_1_pb_2.setObjectName(u"xy_minus_1_pb_2")
        sizePolicy3.setHeightForWidth(self.xy_minus_1_pb_2.sizePolicy().hasHeightForWidth())
        self.xy_minus_1_pb_2.setSizePolicy(sizePolicy3)
        self.xy_minus_1_pb_2.setMinimumSize(QSize(70, 23))
        self.xy_minus_1_pb_2.setMaximumSize(QSize(70, 23))
        self.xy_minus_1_pb_2.setFont(font)
        self.xy_minus_1_pb_2.setAutoRepeat(True)

        self.gridLayout_29.addWidget(self.xy_minus_1_pb_2, 2, 1, 1, 1)


        self.verticalLayout_20.addLayout(self.gridLayout_29)


        self.jog_layout_2.addLayout(self.verticalLayout_20, 0, 1, 1, 1)

        self.line_25 = QFrame(self.frame_2)
        self.line_25.setObjectName(u"line_25")
        self.line_25.setLineWidth(1)
        self.line_25.setFrameShape(QFrame.Shape.HLine)
        self.line_25.setFrameShadow(QFrame.Shadow.Sunken)

        self.jog_layout_2.addWidget(self.line_25, 1, 1, 1, 1)

        self.line_26 = QFrame(self.frame_2)
        self.line_26.setObjectName(u"line_26")
        self.line_26.setFrameShape(QFrame.Shape.HLine)
        self.line_26.setFrameShadow(QFrame.Shadow.Sunken)

        self.jog_layout_2.addWidget(self.line_26, 1, 0, 1, 1)


        self.gridLayoutDirections_2.addLayout(self.jog_layout_2, 1, 0, 1, 1)

        self.droGridLayout_alignment = QGridLayout()
        self.droGridLayout_alignment.setObjectName(u"droGridLayout_alignment")
        self.droGridLayout_alignment.setHorizontalSpacing(0)
        self.droGridLayout_alignment.setVerticalSpacing(2)
        self.droGridLayout_alignment.setContentsMargins(0, 0, 0, 0)
        self.z_axis_l_2 = QLabel(self.frame_2)
        self.z_axis_l_2.setObjectName(u"z_axis_l_2")
        sizePolicy7.setHeightForWidth(self.z_axis_l_2.sizePolicy().hasHeightForWidth())
        self.z_axis_l_2.setSizePolicy(sizePolicy7)
        self.z_axis_l_2.setMinimumSize(QSize(0, 12))
        self.z_axis_l_2.setMaximumSize(QSize(16777215, 13))
        self.z_axis_l_2.setFont(font)
        self.z_axis_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.z_axis_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.z_axis_l_2, 0, 3, 1, 1)

        self.mpos_y_l_2 = QLabel(self.frame_2)
        self.mpos_y_l_2.setObjectName(u"mpos_y_l_2")
        sizePolicy7.setHeightForWidth(self.mpos_y_l_2.sizePolicy().hasHeightForWidth())
        self.mpos_y_l_2.setSizePolicy(sizePolicy7)
        self.mpos_y_l_2.setMinimumSize(QSize(0, 12))
        self.mpos_y_l_2.setMaximumSize(QSize(16777215, 13))
        self.mpos_y_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_y_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.mpos_y_l_2, 1, 2, 1, 1)

        self.x_axis_l_2 = QLabel(self.frame_2)
        self.x_axis_l_2.setObjectName(u"x_axis_l_2")
        sizePolicy7.setHeightForWidth(self.x_axis_l_2.sizePolicy().hasHeightForWidth())
        self.x_axis_l_2.setSizePolicy(sizePolicy7)
        self.x_axis_l_2.setMinimumSize(QSize(0, 12))
        self.x_axis_l_2.setMaximumSize(QSize(16777215, 13))
        self.x_axis_l_2.setFont(font)
        self.x_axis_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.x_axis_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.x_axis_l_2, 0, 1, 1, 1)

        self.mpos_z_l_2 = QLabel(self.frame_2)
        self.mpos_z_l_2.setObjectName(u"mpos_z_l_2")
        sizePolicy7.setHeightForWidth(self.mpos_z_l_2.sizePolicy().hasHeightForWidth())
        self.mpos_z_l_2.setSizePolicy(sizePolicy7)
        self.mpos_z_l_2.setMinimumSize(QSize(0, 12))
        self.mpos_z_l_2.setMaximumSize(QSize(16777215, 13))
        self.mpos_z_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_z_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.mpos_z_l_2, 1, 3, 1, 1)

        self.mpos_x_l_2 = QLabel(self.frame_2)
        self.mpos_x_l_2.setObjectName(u"mpos_x_l_2")
        sizePolicy7.setHeightForWidth(self.mpos_x_l_2.sizePolicy().hasHeightForWidth())
        self.mpos_x_l_2.setSizePolicy(sizePolicy7)
        self.mpos_x_l_2.setMinimumSize(QSize(0, 12))
        self.mpos_x_l_2.setMaximumSize(QSize(16777215, 13))
        self.mpos_x_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_x_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.mpos_x_l_2, 1, 1, 1, 1)

        self.wpos_l_2 = QLabel(self.frame_2)
        self.wpos_l_2.setObjectName(u"wpos_l_2")
        sizePolicy7.setHeightForWidth(self.wpos_l_2.sizePolicy().hasHeightForWidth())
        self.wpos_l_2.setSizePolicy(sizePolicy7)
        self.wpos_l_2.setMinimumSize(QSize(0, 12))
        self.wpos_l_2.setMaximumSize(QSize(16777215, 13))
        self.wpos_l_2.setFont(font)
        self.wpos_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.wpos_l_2, 2, 0, 1, 1)

        self.wpos_x_l_2 = QLabel(self.frame_2)
        self.wpos_x_l_2.setObjectName(u"wpos_x_l_2")
        sizePolicy7.setHeightForWidth(self.wpos_x_l_2.sizePolicy().hasHeightForWidth())
        self.wpos_x_l_2.setSizePolicy(sizePolicy7)
        self.wpos_x_l_2.setMinimumSize(QSize(0, 12))
        self.wpos_x_l_2.setMaximumSize(QSize(16777215, 13))
        self.wpos_x_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_x_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.wpos_x_l_2, 2, 1, 1, 1)

        self.mpos_l_2 = QLabel(self.frame_2)
        self.mpos_l_2.setObjectName(u"mpos_l_2")
        sizePolicy7.setHeightForWidth(self.mpos_l_2.sizePolicy().hasHeightForWidth())
        self.mpos_l_2.setSizePolicy(sizePolicy7)
        self.mpos_l_2.setMinimumSize(QSize(0, 12))
        self.mpos_l_2.setMaximumSize(QSize(16777215, 13))
        self.mpos_l_2.setFont(font)
        self.mpos_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.mpos_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.mpos_l_2, 1, 0, 1, 1)

        self.wpos_z_l_2 = QLabel(self.frame_2)
        self.wpos_z_l_2.setObjectName(u"wpos_z_l_2")
        sizePolicy7.setHeightForWidth(self.wpos_z_l_2.sizePolicy().hasHeightForWidth())
        self.wpos_z_l_2.setSizePolicy(sizePolicy7)
        self.wpos_z_l_2.setMinimumSize(QSize(0, 12))
        self.wpos_z_l_2.setMaximumSize(QSize(16777215, 13))
        self.wpos_z_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_z_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.wpos_z_l_2, 2, 3, 1, 1)

        self.axis_l_2 = QLabel(self.frame_2)
        self.axis_l_2.setObjectName(u"axis_l_2")
        sizePolicy7.setHeightForWidth(self.axis_l_2.sizePolicy().hasHeightForWidth())
        self.axis_l_2.setSizePolicy(sizePolicy7)
        self.axis_l_2.setMinimumSize(QSize(0, 12))
        self.axis_l_2.setMaximumSize(QSize(16777215, 13))
        self.axis_l_2.setFont(font)
        self.axis_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.axis_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.axis_l_2, 0, 0, 1, 1)

        self.y_axis_l_2 = QLabel(self.frame_2)
        self.y_axis_l_2.setObjectName(u"y_axis_l_2")
        sizePolicy7.setHeightForWidth(self.y_axis_l_2.sizePolicy().hasHeightForWidth())
        self.y_axis_l_2.setSizePolicy(sizePolicy7)
        self.y_axis_l_2.setMinimumSize(QSize(0, 12))
        self.y_axis_l_2.setMaximumSize(QSize(16777215, 13))
        self.y_axis_l_2.setFont(font)
        self.y_axis_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.y_axis_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.y_axis_l_2, 0, 2, 1, 1)

        self.wpos_y_l_2 = QLabel(self.frame_2)
        self.wpos_y_l_2.setObjectName(u"wpos_y_l_2")
        sizePolicy7.setHeightForWidth(self.wpos_y_l_2.sizePolicy().hasHeightForWidth())
        self.wpos_y_l_2.setSizePolicy(sizePolicy7)
        self.wpos_y_l_2.setMinimumSize(QSize(0, 12))
        self.wpos_y_l_2.setMaximumSize(QSize(16777215, 13))
        self.wpos_y_l_2.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.wpos_y_l_2.setFrameShape(QFrame.Shape.NoFrame)

        self.droGridLayout_alignment.addWidget(self.wpos_y_l_2, 2, 2, 1, 1)


        self.gridLayoutDirections_2.addLayout(self.droGridLayout_alignment, 0, 0, 1, 1)


        self.horizontalLayout_23.addLayout(self.gridLayoutDirections_2)


        self.verticalLayout_14.addWidget(self.frame_2)

        self.verticalSpacer_9 = QSpacerItem(20, 26, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.verticalLayout_14.addItem(self.verticalSpacer_9)


        self.horizontalLayout_18.addLayout(self.verticalLayout_14)

        self.verticalLayout_16 = QVBoxLayout()
        self.verticalLayout_16.setObjectName(u"verticalLayout_16")
        self.alignCanvasWidget = VispyCanvas(self.align_tab)
        self.alignCanvasWidget.setObjectName(u"alignCanvasWidget")

        self.verticalLayout_16.addWidget(self.alignCanvasWidget)

        self.horizontalLayout_28 = QHBoxLayout()
        self.horizontalLayout_28.setObjectName(u"horizontalLayout_28")
        self.flip_horizontally_tb = QToolButton(self.align_tab)
        self.flip_horizontally_tb.setObjectName(u"flip_horizontally_tb")
        self.flip_horizontally_tb.setMinimumSize(QSize(0, 20))
        self.flip_horizontally_tb.setMaximumSize(QSize(16777215, 20))
        self.flip_horizontally_tb.setCheckable(True)
        self.flip_horizontally_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.horizontalLayout_28.addWidget(self.flip_horizontally_tb)

        self.flip_vertically_tb = QToolButton(self.align_tab)
        self.flip_vertically_tb.setObjectName(u"flip_vertically_tb")
        self.flip_vertically_tb.setMinimumSize(QSize(0, 20))
        self.flip_vertically_tb.setMaximumSize(QSize(16777215, 20))
        self.flip_vertically_tb.setCheckable(True)
        self.flip_vertically_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)

        self.horizontalLayout_28.addWidget(self.flip_vertically_tb)

        self.horizontalSpacer_14 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_28.addItem(self.horizontalSpacer_14)

        self.load_align_layer_tb = QToolButton(self.align_tab)
        self.load_align_layer_tb.setObjectName(u"load_align_layer_tb")
        self.load_align_layer_tb.setMinimumSize(QSize(0, 20))
        self.load_align_layer_tb.setMaximumSize(QSize(16777215, 20))
        self.load_align_layer_tb.setIcon(icon2)

        self.horizontalLayout_28.addWidget(self.load_align_layer_tb)


        self.verticalLayout_16.addLayout(self.horizontalLayout_28)

        self.verticalLayout_16.setStretch(0, 10)

        self.horizontalLayout_18.addLayout(self.verticalLayout_16)

        self.verticalLayout_21 = QVBoxLayout()
        self.verticalLayout_21.setObjectName(u"verticalLayout_21")
        self.verticalLayout_22 = QVBoxLayout()
        self.verticalLayout_22.setObjectName(u"verticalLayout_22")
        self.align_points_tw = QTableWidget(self.align_tab)
        if (self.align_points_tw.columnCount() < 4):
            self.align_points_tw.setColumnCount(4)
        self.align_points_tw.setObjectName(u"align_points_tw")
        sizePolicy.setHeightForWidth(self.align_points_tw.sizePolicy().hasHeightForWidth())
        self.align_points_tw.setSizePolicy(sizePolicy)
        self.align_points_tw.setMinimumSize(QSize(200, 0))
        self.align_points_tw.setMaximumSize(QSize(500, 16777215))
        self.align_points_tw.setSizeAdjustPolicy(QAbstractScrollArea.SizeAdjustPolicy.AdjustIgnored)
        self.align_points_tw.setColumnCount(4)
        self.align_points_tw.horizontalHeader().setCascadingSectionResizes(False)
        self.align_points_tw.horizontalHeader().setDefaultSectionSize(100)

        self.verticalLayout_22.addWidget(self.align_points_tw)

        self.horizontalLayout_29 = QHBoxLayout()
        self.horizontalLayout_29.setObjectName(u"horizontalLayout_29")
        self.add_point_tb = QToolButton(self.align_tab)
        self.add_point_tb.setObjectName(u"add_point_tb")
        self.add_point_tb.setMinimumSize(QSize(50, 50))
        font3 = QFont()
        font3.setPointSize(14)
        font3.setBold(True)
        self.add_point_tb.setFont(font3)
        icon22 = QIcon()
        icon22.addFile(u":/resources/resources/icons/point-add.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.add_point_tb.setIcon(icon22)
        self.add_point_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.add_point_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_29.addWidget(self.add_point_tb)

        self.remove_point_tb = QToolButton(self.align_tab)
        self.remove_point_tb.setObjectName(u"remove_point_tb")
        sizePolicy3.setHeightForWidth(self.remove_point_tb.sizePolicy().hasHeightForWidth())
        self.remove_point_tb.setSizePolicy(sizePolicy3)
        self.remove_point_tb.setMinimumSize(QSize(50, 50))
        self.remove_point_tb.setFont(font3)
        self.remove_point_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        icon23 = QIcon()
        icon23.addFile(u":/resources/resources/icons/point-remove.svg", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.remove_point_tb.setIcon(icon23)
        self.remove_point_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_29.addWidget(self.remove_point_tb)

        self.horizontalSpacer_13 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_29.addItem(self.horizontalSpacer_13)

        self.apply_alignment_tb = QToolButton(self.align_tab)
        self.apply_alignment_tb.setObjectName(u"apply_alignment_tb")
        self.apply_alignment_tb.setMinimumSize(QSize(50, 50))
        self.apply_alignment_tb.setIcon(icon13)
        self.apply_alignment_tb.setCheckable(True)
        self.apply_alignment_tb.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
        self.apply_alignment_tb.setIconSize(QSize(32, 32))

        self.horizontalLayout_29.addWidget(self.apply_alignment_tb)


        self.verticalLayout_22.addLayout(self.horizontalLayout_29)


        self.verticalLayout_21.addLayout(self.verticalLayout_22)

        self.horizontalLayout_30 = QHBoxLayout()
        self.horizontalLayout_30.setObjectName(u"horizontalLayout_30")
        self.label_17 = QLabel(self.align_tab)
        self.label_17.setObjectName(u"label_17")
        sizePolicy3.setHeightForWidth(self.label_17.sizePolicy().hasHeightForWidth())
        self.label_17.setSizePolicy(sizePolicy3)
        self.label_17.setMinimumSize(QSize(0, 20))
        self.label_17.setMaximumSize(QSize(16777215, 20))

        self.horizontalLayout_30.addWidget(self.label_17)

        self.horizontalSpacer_15 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_30.addItem(self.horizontalSpacer_15)

        self.label_18 = QLabel(self.align_tab)
        self.label_18.setObjectName(u"label_18")
        sizePolicy14 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy14.setHorizontalStretch(0)
        sizePolicy14.setVerticalStretch(0)
        sizePolicy14.setHeightForWidth(self.label_18.sizePolicy().hasHeightForWidth())
        self.label_18.setSizePolicy(sizePolicy14)
        self.label_18.setMinimumSize(QSize(0, 20))
        self.label_18.setMaximumSize(QSize(16777215, 20))

        self.horizontalLayout_30.addWidget(self.label_18)


        self.verticalLayout_21.addLayout(self.horizontalLayout_30)


        self.horizontalLayout_18.addLayout(self.verticalLayout_21)

        self.horizontalLayout_18.setStretch(0, 3)
        self.horizontalLayout_18.setStretch(1, 10)
        self.horizontalLayout_18.setStretch(2, 3)

        self.horizontalLayout_17.addLayout(self.horizontalLayout_18)


        self.horizontalLayout_7.addLayout(self.horizontalLayout_17)

        self.main_tab_widget.addTab(self.align_tab, "")
        self.settings_tab = QWidget()
        self.settings_tab.setObjectName(u"settings_tab")
        self.verticalLayout_12 = QVBoxLayout(self.settings_tab)
        self.verticalLayout_12.setObjectName(u"verticalLayout_12")
        self.settings_sub_tab = QTabWidget(self.settings_tab)
        self.settings_sub_tab.setObjectName(u"settings_sub_tab")
        self.settings_sub_tab.setEnabled(True)
        self.application_settings_tab = QWidget()
        self.application_settings_tab.setObjectName(u"application_settings_tab")
        self.gridLayout_9 = QGridLayout(self.application_settings_tab)
        self.gridLayout_9.setObjectName(u"gridLayout_9")
        self.verticalSpacer_12 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_9.addItem(self.verticalSpacer_12, 5, 0, 1, 1)

        self.gridLayout_10 = QGridLayout()
        self.gridLayout_10.setObjectName(u"gridLayout_10")
        self.allignment_drill_diameter_la_2 = QLabel(self.application_settings_tab)
        self.allignment_drill_diameter_la_2.setObjectName(u"allignment_drill_diameter_la_2")
        sizePolicy3.setHeightForWidth(self.allignment_drill_diameter_la_2.sizePolicy().hasHeightForWidth())
        self.allignment_drill_diameter_la_2.setSizePolicy(sizePolicy3)
        self.allignment_drill_diameter_la_2.setMinimumSize(QSize(200, 0))
        self.allignment_drill_diameter_la_2.setMaximumSize(QSize(130, 16777215))
        self.allignment_drill_diameter_la_2.setFont(font)
        self.allignment_drill_diameter_la_2.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.allignment_drill_diameter_la_2, 0, 0, 1, 1)

        self.serial_error_warning_threshold_sb = QSpinBox(self.application_settings_tab)
        self.serial_error_warning_threshold_sb.setObjectName(u"serial_error_warning_threshold_sb")
        sizePolicy3.setHeightForWidth(self.serial_error_warning_threshold_sb.sizePolicy().hasHeightForWidth())
        self.serial_error_warning_threshold_sb.setSizePolicy(sizePolicy3)
        self.serial_error_warning_threshold_sb.setMinimumSize(QSize(252, 0))
        self.serial_error_warning_threshold_sb.setMaximumSize(QSize(252, 16777215))
        self.serial_error_warning_threshold_sb.setFont(font)
        self.serial_error_warning_threshold_sb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.serial_error_warning_threshold_sb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.serial_error_warning_threshold_sb.setValue(3)

        self.gridLayout_10.addWidget(self.serial_error_warning_threshold_sb, 0, 1, 1, 1)

        self.allignment_drill_diameter_la_3 = QLabel(self.application_settings_tab)
        self.allignment_drill_diameter_la_3.setObjectName(u"allignment_drill_diameter_la_3")
        sizePolicy3.setHeightForWidth(self.allignment_drill_diameter_la_3.sizePolicy().hasHeightForWidth())
        self.allignment_drill_diameter_la_3.setSizePolicy(sizePolicy3)
        self.allignment_drill_diameter_la_3.setMinimumSize(QSize(200, 0))
        self.allignment_drill_diameter_la_3.setMaximumSize(QSize(130, 16777215))
        self.allignment_drill_diameter_la_3.setFont(font)
        self.allignment_drill_diameter_la_3.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.allignment_drill_diameter_la_3, 1, 0, 1, 1)

        self.serial_error_critical_threshold_sb = QSpinBox(self.application_settings_tab)
        self.serial_error_critical_threshold_sb.setObjectName(u"serial_error_critical_threshold_sb")
        sizePolicy3.setHeightForWidth(self.serial_error_critical_threshold_sb.sizePolicy().hasHeightForWidth())
        self.serial_error_critical_threshold_sb.setSizePolicy(sizePolicy3)
        self.serial_error_critical_threshold_sb.setMinimumSize(QSize(252, 0))
        self.serial_error_critical_threshold_sb.setMaximumSize(QSize(252, 16777215))
        self.serial_error_critical_threshold_sb.setFont(font)
        self.serial_error_critical_threshold_sb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.serial_error_critical_threshold_sb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.serial_error_critical_threshold_sb.setValue(10)

        self.gridLayout_10.addWidget(self.serial_error_critical_threshold_sb, 1, 1, 1, 1)

        self.grbl_simulator_la = QLabel(self.application_settings_tab)
        self.grbl_simulator_la.setObjectName(u"grbl_simulator_la")
        sizePolicy3.setHeightForWidth(self.grbl_simulator_la.sizePolicy().hasHeightForWidth())
        self.grbl_simulator_la.setSizePolicy(sizePolicy3)
        self.grbl_simulator_la.setMinimumSize(QSize(200, 0))
        self.grbl_simulator_la.setFont(font)
        self.grbl_simulator_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.grbl_simulator_la, 2, 0, 1, 1)

        self.grbl_simulator_chb = QCheckBox(self.application_settings_tab)
        self.grbl_simulator_chb.setObjectName(u"grbl_simulator_chb")

        self.gridLayout_10.addWidget(self.grbl_simulator_chb, 2, 1, 1, 1)

        self.grbl_simulator_speed_la = QLabel(self.application_settings_tab)
        self.grbl_simulator_speed_la.setObjectName(u"grbl_simulator_speed_la")
        sizePolicy3.setHeightForWidth(self.grbl_simulator_speed_la.sizePolicy().hasHeightForWidth())
        self.grbl_simulator_speed_la.setSizePolicy(sizePolicy3)
        self.grbl_simulator_speed_la.setMinimumSize(QSize(200, 0))
        self.grbl_simulator_speed_la.setFont(font)
        self.grbl_simulator_speed_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.grbl_simulator_speed_la, 3, 0, 1, 1)

        self.grbl_simulator_speed_dsb = QDoubleSpinBox(self.application_settings_tab)
        self.grbl_simulator_speed_dsb.setObjectName(u"grbl_simulator_speed_dsb")
        sizePolicy3.setHeightForWidth(self.grbl_simulator_speed_dsb.sizePolicy().hasHeightForWidth())
        self.grbl_simulator_speed_dsb.setSizePolicy(sizePolicy3)
        self.grbl_simulator_speed_dsb.setMinimumSize(QSize(252, 0))
        self.grbl_simulator_speed_dsb.setMaximumSize(QSize(252, 16777215))
        self.grbl_simulator_speed_dsb.setFont(font)
        self.grbl_simulator_speed_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.grbl_simulator_speed_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.grbl_simulator_speed_dsb.setDecimals(1)
        self.grbl_simulator_speed_dsb.setMinimum(0.100000000000000)
        self.grbl_simulator_speed_dsb.setMaximum(100.000000000000000)
        self.grbl_simulator_speed_dsb.setValue(1.000000000000000)

        self.gridLayout_10.addWidget(self.grbl_simulator_speed_dsb, 3, 1, 1, 1)

        self.confirm_play_la = QLabel(self.application_settings_tab)
        self.confirm_play_la.setObjectName(u"confirm_play_la")
        sizePolicy3.setHeightForWidth(self.confirm_play_la.sizePolicy().hasHeightForWidth())
        self.confirm_play_la.setSizePolicy(sizePolicy3)
        self.confirm_play_la.setMinimumSize(QSize(200, 0))
        self.confirm_play_la.setFont(font)
        self.confirm_play_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.confirm_play_la, 4, 0, 1, 1)

        self.confirm_play_chb = QCheckBox(self.application_settings_tab)
        self.confirm_play_chb.setObjectName(u"confirm_play_chb")

        self.gridLayout_10.addWidget(self.confirm_play_chb, 4, 1, 1, 1)

        self.confirm_homing_la = QLabel(self.application_settings_tab)
        self.confirm_homing_la.setObjectName(u"confirm_homing_la")
        sizePolicy3.setHeightForWidth(self.confirm_homing_la.sizePolicy().hasHeightForWidth())
        self.confirm_homing_la.setSizePolicy(sizePolicy3)
        self.confirm_homing_la.setMinimumSize(QSize(200, 0))
        self.confirm_homing_la.setFont(font)
        self.confirm_homing_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.confirm_homing_la, 5, 0, 1, 1)

        self.confirm_homing_chb = QCheckBox(self.application_settings_tab)
        self.confirm_homing_chb.setObjectName(u"confirm_homing_chb")

        self.gridLayout_10.addWidget(self.confirm_homing_chb, 5, 1, 1, 1)

        self.confirm_tool_change_la = QLabel(self.application_settings_tab)
        self.confirm_tool_change_la.setObjectName(u"confirm_tool_change_la")
        sizePolicy3.setHeightForWidth(self.confirm_tool_change_la.sizePolicy().hasHeightForWidth())
        self.confirm_tool_change_la.setSizePolicy(sizePolicy3)
        self.confirm_tool_change_la.setMinimumSize(QSize(200, 0))
        self.confirm_tool_change_la.setFont(font)
        self.confirm_tool_change_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.confirm_tool_change_la, 6, 0, 1, 1)

        self.confirm_tool_change_chb = QCheckBox(self.application_settings_tab)
        self.confirm_tool_change_chb.setObjectName(u"confirm_tool_change_chb")

        self.gridLayout_10.addWidget(self.confirm_tool_change_chb, 6, 1, 1, 1)

        self.confirm_zero_la = QLabel(self.application_settings_tab)
        self.confirm_zero_la.setObjectName(u"confirm_zero_la")
        sizePolicy3.setHeightForWidth(self.confirm_zero_la.sizePolicy().hasHeightForWidth())
        self.confirm_zero_la.setSizePolicy(sizePolicy3)
        self.confirm_zero_la.setMinimumSize(QSize(200, 0))
        self.confirm_zero_la.setFont(font)
        self.confirm_zero_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_10.addWidget(self.confirm_zero_la, 7, 0, 1, 1)

        self.confirm_zero_chb = QCheckBox(self.application_settings_tab)
        self.confirm_zero_chb.setObjectName(u"confirm_zero_chb")

        self.gridLayout_10.addWidget(self.confirm_zero_chb, 7, 1, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_10, 7, 0, 1, 1)

        self.layer_colors_section_la = QLabel(self.application_settings_tab)
        self.layer_colors_section_la.setObjectName(u"layer_colors_section_la")
        sizePolicy3.setHeightForWidth(self.layer_colors_section_la.sizePolicy().hasHeightForWidth())
        self.layer_colors_section_la.setSizePolicy(sizePolicy3)
        self.layer_colors_section_la.setMinimumSize(QSize(210, 0))
        self.layer_colors_section_la.setMaximumSize(QSize(300, 20))
        font4 = QFont()
        font4.setPointSize(12)
        font4.setBold(True)
        self.layer_colors_section_la.setFont(font4)

        self.gridLayout_9.addWidget(self.layer_colors_section_la, 0, 0, 1, 1)

        self.line_17 = QFrame(self.application_settings_tab)
        self.line_17.setObjectName(u"line_17")
        self.line_17.setFrameShape(QFrame.Shape.HLine)
        self.line_17.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_9.addWidget(self.line_17, 4, 0, 1, 1)

        self.gridLayout_12 = QGridLayout()
        self.gridLayout_12.setObjectName(u"gridLayout_12")
        self.top_layer_color_pb = QPushButton(self.application_settings_tab)
        self.top_layer_color_pb.setObjectName(u"top_layer_color_pb")

        self.gridLayout_12.addWidget(self.top_layer_color_pb, 0, 0, 1, 1)

        self.bottom_layer_color_pb = QPushButton(self.application_settings_tab)
        self.bottom_layer_color_pb.setObjectName(u"bottom_layer_color_pb")

        self.gridLayout_12.addWidget(self.bottom_layer_color_pb, 1, 0, 1, 1)

        self.bottom_layer_color_la = QLabel(self.application_settings_tab)
        self.bottom_layer_color_la.setObjectName(u"bottom_layer_color_la")
        self.bottom_layer_color_la.setMinimumSize(QSize(150, 0))
        self.bottom_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.bottom_layer_color_la, 1, 1, 1, 1)

        self.drill_layer_color_pb = QPushButton(self.application_settings_tab)
        self.drill_layer_color_pb.setObjectName(u"drill_layer_color_pb")

        self.gridLayout_12.addWidget(self.drill_layer_color_pb, 3, 0, 1, 1)

        self.nc_top_layer_color_pb = QPushButton(self.application_settings_tab)
        self.nc_top_layer_color_pb.setObjectName(u"nc_top_layer_color_pb")

        self.gridLayout_12.addWidget(self.nc_top_layer_color_pb, 4, 0, 1, 1)

        self.top_layer_color_la = QLabel(self.application_settings_tab)
        self.top_layer_color_la.setObjectName(u"top_layer_color_la")
        self.top_layer_color_la.setMinimumSize(QSize(150, 0))
        self.top_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.top_layer_color_la, 0, 1, 1, 1)

        self.profile_layer_color_pb = QPushButton(self.application_settings_tab)
        self.profile_layer_color_pb.setObjectName(u"profile_layer_color_pb")

        self.gridLayout_12.addWidget(self.profile_layer_color_pb, 2, 0, 1, 1)

        self.nc_bottom_layer_color_pb = QPushButton(self.application_settings_tab)
        self.nc_bottom_layer_color_pb.setObjectName(u"nc_bottom_layer_color_pb")

        self.gridLayout_12.addWidget(self.nc_bottom_layer_color_pb, 5, 0, 1, 1)

        self.profile_layer_color_la = QLabel(self.application_settings_tab)
        self.profile_layer_color_la.setObjectName(u"profile_layer_color_la")
        self.profile_layer_color_la.setMinimumSize(QSize(150, 0))
        self.profile_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.profile_layer_color_la, 2, 1, 1, 1)

        self.drill_layer_color_la = QLabel(self.application_settings_tab)
        self.drill_layer_color_la.setObjectName(u"drill_layer_color_la")
        self.drill_layer_color_la.setMinimumSize(QSize(150, 0))
        self.drill_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.drill_layer_color_la, 3, 1, 1, 1)

        self.nc_top_layer_color_la = QLabel(self.application_settings_tab)
        self.nc_top_layer_color_la.setObjectName(u"nc_top_layer_color_la")
        self.nc_top_layer_color_la.setMinimumSize(QSize(150, 0))
        self.nc_top_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.nc_top_layer_color_la, 4, 1, 1, 1)

        self.nc_bottom_layer_color_la = QLabel(self.application_settings_tab)
        self.nc_bottom_layer_color_la.setObjectName(u"nc_bottom_layer_color_la")
        self.nc_bottom_layer_color_la.setMinimumSize(QSize(150, 0))
        self.nc_bottom_layer_color_la.setFrameShape(QFrame.Shape.NoFrame)

        self.gridLayout_12.addWidget(self.nc_bottom_layer_color_la, 5, 1, 1, 1)


        self.gridLayout_9.addLayout(self.gridLayout_12, 1, 0, 1, 1)

        self.layer_colors_section_la_2 = QLabel(self.application_settings_tab)
        self.layer_colors_section_la_2.setObjectName(u"layer_colors_section_la_2")
        sizePolicy3.setHeightForWidth(self.layer_colors_section_la_2.sizePolicy().hasHeightForWidth())
        self.layer_colors_section_la_2.setSizePolicy(sizePolicy3)
        self.layer_colors_section_la_2.setMinimumSize(QSize(210, 0))
        self.layer_colors_section_la_2.setMaximumSize(QSize(300, 20))
        self.layer_colors_section_la_2.setFont(font4)

        self.gridLayout_9.addWidget(self.layer_colors_section_la_2, 6, 0, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_9.addItem(self.verticalSpacer_2, 8, 0, 1, 1)

        self.verticalSpacer_13 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_9.addItem(self.verticalSpacer_13, 3, 0, 1, 1)

        self.horizontalSpacer_3 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_9.addItem(self.horizontalSpacer_3, 1, 1, 3, 1)

        self.horizontalSpacer_17 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_9.addItem(self.horizontalSpacer_17, 7, 1, 1, 1)

        self.settings_sub_tab.addTab(self.application_settings_tab, "")
        self.jobs_machine_settings_tab = QScrollArea()
        self.jobs_machine_settings_tab.setObjectName(u"jobs_machine_settings_tab")
        self.jobs_machine_settings_tab.setFrameShape(QFrame.Shape.NoFrame)
        self.jobs_machine_settings_tab.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.jobs_machine_settings_tab.setWidgetResizable(True)
        self.jobs_machine_settings_tab_scroll = QWidget()
        self.jobs_machine_settings_tab_scroll.setObjectName(u"jobs_machine_settings_tab_scroll")
        self.gridLayout_13 = QGridLayout(self.jobs_machine_settings_tab_scroll)
        self.gridLayout_13.setObjectName(u"gridLayout_13")
        self.horizontalSpacer_tool_change = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.gridLayout_13.addItem(self.horizontalSpacer_tool_change, 26, 1, 1, 1)

        self.gridLayout_20 = QGridLayout()
        self.gridLayout_20.setObjectName(u"gridLayout_20")
        self.gridLayout_20.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.x_axis_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.x_axis_la.setObjectName(u"x_axis_la")
        sizePolicy3.setHeightForWidth(self.x_axis_la.sizePolicy().hasHeightForWidth())
        self.x_axis_la.setSizePolicy(sizePolicy3)
        self.x_axis_la.setMinimumSize(QSize(150, 20))
        self.x_axis_la.setMaximumSize(QSize(150, 20))
        self.x_axis_la.setFont(font)
        self.x_axis_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_20.addWidget(self.x_axis_la, 0, 1, 1, 1)

        self.x_la_2 = QLabel(self.jobs_machine_settings_tab_scroll)
        self.x_la_2.setObjectName(u"x_la_2")
        sizePolicy3.setHeightForWidth(self.x_la_2.sizePolicy().hasHeightForWidth())
        self.x_la_2.setSizePolicy(sizePolicy3)
        self.x_la_2.setMinimumSize(QSize(150, 20))
        self.x_la_2.setMaximumSize(QSize(150, 20))
        self.x_la_2.setFont(font)
        self.x_la_2.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_20.addWidget(self.x_la_2, 0, 2, 1, 1)

        self.mirroring_axis_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.mirroring_axis_la.setObjectName(u"mirroring_axis_la")
        sizePolicy3.setHeightForWidth(self.mirroring_axis_la.sizePolicy().hasHeightForWidth())
        self.mirroring_axis_la.setSizePolicy(sizePolicy3)
        self.mirroring_axis_la.setMinimumSize(QSize(130, 0))
        self.mirroring_axis_la.setMaximumSize(QSize(130, 16777215))
        self.mirroring_axis_la.setFont(font)
        self.mirroring_axis_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_20.addWidget(self.mirroring_axis_la, 1, 0, 1, 1)

        self.x_mirror_rb = QRadioButton(self.jobs_machine_settings_tab_scroll)
        self.x_mirror_rb.setObjectName(u"x_mirror_rb")
        sizePolicy3.setHeightForWidth(self.x_mirror_rb.sizePolicy().hasHeightForWidth())
        self.x_mirror_rb.setSizePolicy(sizePolicy3)
        self.x_mirror_rb.setMaximumSize(QSize(120, 20))

        self.gridLayout_20.addWidget(self.x_mirror_rb, 1, 1, 1, 1)

        self.y_mirror_rb = QRadioButton(self.jobs_machine_settings_tab_scroll)
        self.y_mirror_rb.setObjectName(u"y_mirror_rb")
        sizePolicy3.setHeightForWidth(self.y_mirror_rb.sizePolicy().hasHeightForWidth())
        self.y_mirror_rb.setSizePolicy(sizePolicy3)
        self.y_mirror_rb.setMaximumSize(QSize(120, 20))

        self.gridLayout_20.addWidget(self.y_mirror_rb, 1, 2, 1, 1)

        self.horizontalSpacer_9 = QSpacerItem(130, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_20.addItem(self.horizontalSpacer_9, 0, 0, 1, 1)


        self.gridLayout_13.addLayout(self.gridLayout_20, 3, 0, 1, 1)

        self.probe_settings_section_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.probe_settings_section_la.setObjectName(u"probe_settings_section_la")
        sizePolicy3.setHeightForWidth(self.probe_settings_section_la.sizePolicy().hasHeightForWidth())
        self.probe_settings_section_la.setSizePolicy(sizePolicy3)
        self.probe_settings_section_la.setFont(font4)

        self.gridLayout_13.addWidget(self.probe_settings_section_la, 7, 0, 1, 1)

        self.verticalSpacer_6 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_13.addItem(self.verticalSpacer_6, 10, 0, 1, 1)

        self.verticalSpacer_8 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_13.addItem(self.verticalSpacer_8, 21, 0, 1, 1)

        self.line_10 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_10.setObjectName(u"line_10")
        self.line_10.setFrameShape(QFrame.Shape.HLine)
        self.line_10.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_10, 19, 0, 1, 1)

        self.verticalSpacer_5 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_13.addItem(self.verticalSpacer_5, 5, 0, 1, 1)

        self.jobs_common_settings_section_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.jobs_common_settings_section_la.setObjectName(u"jobs_common_settings_section_la")
        sizePolicy3.setHeightForWidth(self.jobs_common_settings_section_la.sizePolicy().hasHeightForWidth())
        self.jobs_common_settings_section_la.setSizePolicy(sizePolicy3)
        self.jobs_common_settings_section_la.setMinimumSize(QSize(210, 0))
        self.jobs_common_settings_section_la.setMaximumSize(QSize(300, 20))
        self.jobs_common_settings_section_la.setFont(font4)

        self.gridLayout_13.addWidget(self.jobs_common_settings_section_la, 1, 0, 1, 1)

        self.line_16 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_16.setObjectName(u"line_16")
        self.line_16.setFrameShape(QFrame.Shape.HLine)
        self.line_16.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_16, 6, 0, 1, 1)

        self.gridLayout_19 = QGridLayout()
        self.gridLayout_19.setObjectName(u"gridLayout_19")
        self.gridLayout_19.setVerticalSpacing(2)
        self.feedrate_z_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.feedrate_z_dsb.setObjectName(u"feedrate_z_dsb")
        self.feedrate_z_dsb.setMinimumSize(QSize(252, 0))
        self.feedrate_z_dsb.setMaximumSize(QSize(252, 16777215))
        self.feedrate_z_dsb.setFont(font)
        self.feedrate_z_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.feedrate_z_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.feedrate_z_dsb.setMinimum(1.000000000000000)
        self.feedrate_z_dsb.setMaximum(100000.000000000000000)
        self.feedrate_z_dsb.setSingleStep(1.000000000000000)

        self.gridLayout_19.addWidget(self.feedrate_z_dsb, 1, 1, 1, 1)

        self.z_feedrate_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.z_feedrate_la.setObjectName(u"z_feedrate_la")
        sizePolicy14.setHeightForWidth(self.z_feedrate_la.sizePolicy().hasHeightForWidth())
        self.z_feedrate_la.setSizePolicy(sizePolicy14)
        self.z_feedrate_la.setMinimumSize(QSize(130, 0))
        self.z_feedrate_la.setMaximumSize(QSize(130, 16777215))
        self.z_feedrate_la.setFont(font)
        self.z_feedrate_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_19.addWidget(self.z_feedrate_la, 1, 0, 1, 1)

        self.xy_feedrate_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.xy_feedrate_la.setObjectName(u"xy_feedrate_la")
        sizePolicy3.setHeightForWidth(self.xy_feedrate_la.sizePolicy().hasHeightForWidth())
        self.xy_feedrate_la.setSizePolicy(sizePolicy3)
        self.xy_feedrate_la.setMinimumSize(QSize(130, 0))
        self.xy_feedrate_la.setMaximumSize(QSize(130, 16777215))
        self.xy_feedrate_la.setFont(font)
        self.xy_feedrate_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_19.addWidget(self.xy_feedrate_la, 0, 0, 1, 1)

        self.feedrate_xy_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.feedrate_xy_dsb.setObjectName(u"feedrate_xy_dsb")
        sizePolicy3.setHeightForWidth(self.feedrate_xy_dsb.sizePolicy().hasHeightForWidth())
        self.feedrate_xy_dsb.setSizePolicy(sizePolicy3)
        self.feedrate_xy_dsb.setMinimumSize(QSize(252, 0))
        self.feedrate_xy_dsb.setMaximumSize(QSize(252, 16777215))
        self.feedrate_xy_dsb.setFont(font)
        self.feedrate_xy_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.feedrate_xy_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.feedrate_xy_dsb.setMinimum(1.000000000000000)
        self.feedrate_xy_dsb.setMaximum(100000.000000000000000)
        self.feedrate_xy_dsb.setSingleStep(1.000000000000000)

        self.gridLayout_19.addWidget(self.feedrate_xy_dsb, 0, 1, 1, 1)

        self.feedrate_probe_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.feedrate_probe_dsb.setObjectName(u"feedrate_probe_dsb")
        self.feedrate_probe_dsb.setMinimumSize(QSize(252, 0))
        self.feedrate_probe_dsb.setMaximumSize(QSize(252, 16777215))
        self.feedrate_probe_dsb.setFont(font)
        self.feedrate_probe_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.feedrate_probe_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.feedrate_probe_dsb.setMinimum(1.000000000000000)
        self.feedrate_probe_dsb.setMaximum(100000.000000000000000)
        self.feedrate_probe_dsb.setSingleStep(1.000000000000000)

        self.gridLayout_19.addWidget(self.feedrate_probe_dsb, 2, 1, 1, 1)

        self.probe_feedrate_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.probe_feedrate_la.setObjectName(u"probe_feedrate_la")
        sizePolicy3.setHeightForWidth(self.probe_feedrate_la.sizePolicy().hasHeightForWidth())
        self.probe_feedrate_la.setSizePolicy(sizePolicy3)
        self.probe_feedrate_la.setMinimumSize(QSize(130, 0))
        self.probe_feedrate_la.setMaximumSize(QSize(130, 16777215))
        self.probe_feedrate_la.setFont(font)
        self.probe_feedrate_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_19.addWidget(self.probe_feedrate_la, 2, 0, 1, 1)

        self.horizontalSpacer_6 = QSpacerItem(200, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_19.addItem(self.horizontalSpacer_6, 0, 2, 1, 1)

        self.horizontalSpacer_7 = QSpacerItem(200, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_19.addItem(self.horizontalSpacer_7, 1, 2, 1, 1)

        self.horizontalSpacer_8 = QSpacerItem(200, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_19.addItem(self.horizontalSpacer_8, 2, 2, 1, 1)


        self.gridLayout_13.addLayout(self.gridLayout_19, 20, 0, 1, 1)

        self.line_15 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_15.setObjectName(u"line_15")
        self.line_15.setFrameShape(QFrame.Shape.HLine)
        self.line_15.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_15, 8, 0, 1, 1)

        self.line_9 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_9.setObjectName(u"line_9")
        self.line_9.setFrameShape(QFrame.Shape.HLine)
        self.line_9.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_9, 17, 0, 1, 1)

        self.verticalSpacer_4 = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_13.addItem(self.verticalSpacer_4, 16, 0, 1, 1)

        self.line_12 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_12.setObjectName(u"line_12")
        self.line_12.setFrameShape(QFrame.Shape.HLine)
        self.line_12.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_12, 0, 0, 1, 1)

        self.verticalLayout_4 = QVBoxLayout()
        self.verticalLayout_4.setSpacing(2)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.gridLayout_21 = QGridLayout()
        self.gridLayout_21.setObjectName(u"gridLayout_21")
        self.gridLayout_21.setHorizontalSpacing(0)
        self.gridLayout_21.setVerticalSpacing(2)
        self.horizontalSpacer_10 = QSpacerItem(180, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.gridLayout_21.addItem(self.horizontalSpacer_10, 0, 0, 1, 1)

        self.hold_on_probe_chb = QCheckBox(self.jobs_machine_settings_tab_scroll)
        self.hold_on_probe_chb.setObjectName(u"hold_on_probe_chb")
        sizePolicy3.setHeightForWidth(self.hold_on_probe_chb.sizePolicy().hasHeightForWidth())
        self.hold_on_probe_chb.setSizePolicy(sizePolicy3)
        self.hold_on_probe_chb.setMinimumSize(QSize(150, 0))
        self.hold_on_probe_chb.setMaximumSize(QSize(150, 16777215))

        self.gridLayout_21.addWidget(self.hold_on_probe_chb, 0, 1, 1, 1)

        self.zeroing_after_probe_chb = QCheckBox(self.jobs_machine_settings_tab_scroll)
        self.zeroing_after_probe_chb.setObjectName(u"zeroing_after_probe_chb")
        sizePolicy3.setHeightForWidth(self.zeroing_after_probe_chb.sizePolicy().hasHeightForWidth())
        self.zeroing_after_probe_chb.setSizePolicy(sizePolicy3)
        self.zeroing_after_probe_chb.setMinimumSize(QSize(150, 0))
        self.zeroing_after_probe_chb.setMaximumSize(QSize(150, 16777215))

        self.gridLayout_21.addWidget(self.zeroing_after_probe_chb, 0, 2, 1, 1)


        self.verticalLayout_4.addLayout(self.gridLayout_21)


        self.gridLayout_13.addLayout(self.verticalLayout_4, 9, 0, 1, 1)

        self.feedrates_section_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.feedrates_section_la.setObjectName(u"feedrates_section_la")
        self.feedrates_section_la.setFont(font4)

        self.gridLayout_13.addWidget(self.feedrates_section_la, 18, 0, 1, 1)

        self.line_11 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_11.setObjectName(u"line_11")
        self.line_11.setFrameShape(QFrame.Shape.HLine)
        self.line_11.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_11, 2, 0, 1, 1)

        self.line_13 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_13.setObjectName(u"line_13")
        self.line_13.setFrameShape(QFrame.Shape.HLine)
        self.line_13.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_13, 4, 0, 1, 1)

        self.line_14 = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_14.setObjectName(u"line_14")
        self.line_14.setFrameShape(QFrame.Shape.HLine)
        self.line_14.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_14, 11, 0, 1, 1)

        self.line_tool_change_procedure_top = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_tool_change_procedure_top.setObjectName(u"line_tool_change_procedure_top")
        self.line_tool_change_procedure_top.setFrameShape(QFrame.Shape.HLine)
        self.line_tool_change_procedure_top.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_tool_change_procedure_top, 22, 0, 1, 1)

        self.tool_change_procedure_section_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_change_procedure_section_la.setObjectName(u"tool_change_procedure_section_la")
        sizePolicy3.setHeightForWidth(self.tool_change_procedure_section_la.sizePolicy().hasHeightForWidth())
        self.tool_change_procedure_section_la.setSizePolicy(sizePolicy3)
        self.tool_change_procedure_section_la.setFont(font4)

        self.gridLayout_13.addWidget(self.tool_change_procedure_section_la, 23, 0, 1, 1)

        self.line_tool_change_procedure = QFrame(self.jobs_machine_settings_tab_scroll)
        self.line_tool_change_procedure.setObjectName(u"line_tool_change_procedure")
        self.line_tool_change_procedure.setFrameShape(QFrame.Shape.HLine)
        self.line_tool_change_procedure.setFrameShadow(QFrame.Shadow.Sunken)

        self.gridLayout_13.addWidget(self.line_tool_change_procedure, 24, 0, 1, 1)

        self.verticalLayout_tool_change = QVBoxLayout()
        self.verticalLayout_tool_change.setObjectName(u"verticalLayout_tool_change")
        self.gridLayout_tool_change = QGridLayout()
        self.gridLayout_tool_change.setObjectName(u"gridLayout_tool_change")
        self.x_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.x_la.setObjectName(u"x_la")
        sizePolicy3.setHeightForWidth(self.x_la.sizePolicy().hasHeightForWidth())
        self.x_la.setSizePolicy(sizePolicy3)
        self.x_la.setMaximumSize(QSize(80, 50))
        self.x_la.setFont(font)
        self.x_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.x_la, 0, 1, 1, 1)

        self.y_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.y_la.setObjectName(u"y_la")
        sizePolicy3.setHeightForWidth(self.y_la.sizePolicy().hasHeightForWidth())
        self.y_la.setSizePolicy(sizePolicy3)
        self.y_la.setMaximumSize(QSize(80, 50))
        self.y_la.setFont(font)
        self.y_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.y_la, 0, 2, 1, 1)

        self.z_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.z_la.setObjectName(u"z_la")
        sizePolicy3.setHeightForWidth(self.z_la.sizePolicy().hasHeightForWidth())
        self.z_la.setSizePolicy(sizePolicy3)
        self.z_la.setMaximumSize(QSize(80, 50))
        self.z_la.setFont(font)
        self.z_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.z_la, 0, 3, 1, 1)

        self.tool_probe_mpos_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_mpos_la.setObjectName(u"tool_probe_mpos_la")
        sizePolicy3.setHeightForWidth(self.tool_probe_mpos_la.sizePolicy().hasHeightForWidth())
        self.tool_probe_mpos_la.setSizePolicy(sizePolicy3)
        self.tool_probe_mpos_la.setMinimumSize(QSize(160, 20))
        self.tool_probe_mpos_la.setMaximumSize(QSize(160, 16777215))
        self.tool_probe_mpos_la.setFont(font)
        self.tool_probe_mpos_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_probe_mpos_la, 1, 0, 1, 1)

        self.tool_probe_x_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_x_mpos_dsb.setObjectName(u"tool_probe_x_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_x_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_x_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_x_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_x_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_x_mpos_dsb.setFont(font)
        self.tool_probe_x_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_x_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_x_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_x_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_x_mpos_dsb, 1, 1, 1, 1)

        self.tool_probe_y_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_y_mpos_dsb.setObjectName(u"tool_probe_y_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_y_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_y_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_y_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_y_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_y_mpos_dsb.setFont(font)
        self.tool_probe_y_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_y_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_y_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_y_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_y_mpos_dsb, 1, 2, 1, 1)

        self.tool_probe_z_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_z_mpos_dsb.setObjectName(u"tool_probe_z_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_z_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_z_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_z_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_z_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_z_mpos_dsb.setFont(font)
        self.tool_probe_z_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_z_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_z_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_z_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_z_mpos_dsb, 1, 3, 1, 1)

        self.tool_probe_wm_pos_chb = QCheckBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_wm_pos_chb.setObjectName(u"tool_probe_wm_pos_chb")
        sizePolicy3.setHeightForWidth(self.tool_probe_wm_pos_chb.sizePolicy().hasHeightForWidth())
        self.tool_probe_wm_pos_chb.setSizePolicy(sizePolicy3)
        self.tool_probe_wm_pos_chb.setMinimumSize(QSize(150, 20))
        self.tool_probe_wm_pos_chb.setMaximumSize(QSize(150, 20))
        self.tool_probe_wm_pos_chb.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.tool_probe_wm_pos_chb.setAutoFillBackground(True)

        self.gridLayout_tool_change.addWidget(self.tool_probe_wm_pos_chb, 1, 4, 1, 1)

        self.tool_probe_wpos_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_wpos_la.setObjectName(u"tool_probe_wpos_la")
        sizePolicy3.setHeightForWidth(self.tool_probe_wpos_la.sizePolicy().hasHeightForWidth())
        self.tool_probe_wpos_la.setSizePolicy(sizePolicy3)
        self.tool_probe_wpos_la.setMinimumSize(QSize(160, 20))
        self.tool_probe_wpos_la.setMaximumSize(QSize(160, 16777215))
        self.tool_probe_wpos_la.setFont(font)
        self.tool_probe_wpos_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_probe_wpos_la, 2, 0, 1, 1)

        self.tool_probe_x_wpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_x_wpos_dsb.setObjectName(u"tool_probe_x_wpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_x_wpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_x_wpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_x_wpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_x_wpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_x_wpos_dsb.setFont(font)
        self.tool_probe_x_wpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_x_wpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_x_wpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_x_wpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_x_wpos_dsb, 2, 1, 1, 1)

        self.tool_probe_y_wpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_y_wpos_dsb.setObjectName(u"tool_probe_y_wpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_y_wpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_y_wpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_y_wpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_y_wpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_y_wpos_dsb.setFont(font)
        self.tool_probe_y_wpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_y_wpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_y_wpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_y_wpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_y_wpos_dsb, 2, 2, 1, 1)

        self.tool_probe_z_wpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_z_wpos_dsb.setObjectName(u"tool_probe_z_wpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_z_wpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_z_wpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_z_wpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_z_wpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_z_wpos_dsb.setFont(font)
        self.tool_probe_z_wpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_z_wpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_z_wpos_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_z_wpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_z_wpos_dsb, 2, 3, 1, 1)

        self.get_tool_probe_pb = QPushButton(self.jobs_machine_settings_tab_scroll)
        self.get_tool_probe_pb.setObjectName(u"get_tool_probe_pb")
        sizePolicy3.setHeightForWidth(self.get_tool_probe_pb.sizePolicy().hasHeightForWidth())
        self.get_tool_probe_pb.setSizePolicy(sizePolicy3)
        self.get_tool_probe_pb.setMinimumSize(QSize(180, 20))
        self.get_tool_probe_pb.setMaximumSize(QSize(180, 20))
        self.get_tool_probe_pb.setFont(font)
        self.get_tool_probe_pb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.get_tool_probe_pb, 2, 4, 1, 1)

        self.tool_probe_z_limit_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_z_limit_la.setObjectName(u"tool_probe_z_limit_la")
        sizePolicy3.setHeightForWidth(self.tool_probe_z_limit_la.sizePolicy().hasHeightForWidth())
        self.tool_probe_z_limit_la.setSizePolicy(sizePolicy3)
        self.tool_probe_z_limit_la.setMinimumSize(QSize(160, 20))
        self.tool_probe_z_limit_la.setMaximumSize(QSize(160, 16777215))
        self.tool_probe_z_limit_la.setFont(font)
        self.tool_probe_z_limit_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_probe_z_limit_la, 3, 0, 1, 1)

        self.tool_probe_z_limit_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_z_limit_dsb.setObjectName(u"tool_probe_z_limit_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_z_limit_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_z_limit_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_z_limit_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_z_limit_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_z_limit_dsb.setFont(font)
        self.tool_probe_z_limit_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.tool_probe_z_limit_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_z_limit_dsb.setMinimum(-1000.000000000000000)
        self.tool_probe_z_limit_dsb.setMaximum(1000.000000000000000)
        self.tool_probe_z_limit_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_z_limit_dsb, 3, 3, 1, 1)

        self.tool_change_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_change_la.setObjectName(u"tool_change_la")
        sizePolicy3.setHeightForWidth(self.tool_change_la.sizePolicy().hasHeightForWidth())
        self.tool_change_la.setSizePolicy(sizePolicy3)
        self.tool_change_la.setMinimumSize(QSize(160, 20))
        self.tool_change_la.setMaximumSize(QSize(160, 16777215))
        self.tool_change_la.setFont(font)
        self.tool_change_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_change_la, 4, 0, 1, 1)

        self.tool_change_x_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_change_x_mpos_dsb.setObjectName(u"tool_change_x_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_change_x_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_change_x_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_change_x_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_change_x_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_change_x_mpos_dsb.setFont(font)
        self.tool_change_x_mpos_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.tool_change_x_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_change_x_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_change_x_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_change_x_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_change_x_mpos_dsb, 4, 1, 1, 1)

        self.tool_change_y_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_change_y_mpos_dsb.setObjectName(u"tool_change_y_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_change_y_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_change_y_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_change_y_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_change_y_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_change_y_mpos_dsb.setFont(font)
        self.tool_change_y_mpos_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.tool_change_y_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_change_y_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_change_y_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_change_y_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_change_y_mpos_dsb, 4, 2, 1, 1)

        self.tool_change_z_mpos_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_change_z_mpos_dsb.setObjectName(u"tool_change_z_mpos_dsb")
        sizePolicy3.setHeightForWidth(self.tool_change_z_mpos_dsb.sizePolicy().hasHeightForWidth())
        self.tool_change_z_mpos_dsb.setSizePolicy(sizePolicy3)
        self.tool_change_z_mpos_dsb.setMinimumSize(QSize(80, 20))
        self.tool_change_z_mpos_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_change_z_mpos_dsb.setFont(font)
        self.tool_change_z_mpos_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.tool_change_z_mpos_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_change_z_mpos_dsb.setMinimum(-1000.000000000000000)
        self.tool_change_z_mpos_dsb.setMaximum(1000.000000000000000)
        self.tool_change_z_mpos_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_change_z_mpos_dsb, 4, 3, 1, 1)

        self.get_tool_change_pb = QPushButton(self.jobs_machine_settings_tab_scroll)
        self.get_tool_change_pb.setObjectName(u"get_tool_change_pb")
        sizePolicy3.setHeightForWidth(self.get_tool_change_pb.sizePolicy().hasHeightForWidth())
        self.get_tool_change_pb.setSizePolicy(sizePolicy3)
        self.get_tool_change_pb.setMinimumSize(QSize(150, 20))
        self.get_tool_change_pb.setMaximumSize(QSize(180, 20))
        self.get_tool_change_pb.setFont(font)
        self.get_tool_change_pb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.get_tool_change_pb, 4, 4, 1, 1)

        self.tool_change_mode_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_change_mode_la.setObjectName(u"tool_change_mode_la")
        sizePolicy3.setHeightForWidth(self.tool_change_mode_la.sizePolicy().hasHeightForWidth())
        self.tool_change_mode_la.setSizePolicy(sizePolicy3)
        self.tool_change_mode_la.setMinimumSize(QSize(160, 20))
        self.tool_change_mode_la.setMaximumSize(QSize(160, 16777215))
        self.tool_change_mode_la.setFont(font)
        self.tool_change_mode_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_change_mode_la, 5, 0, 1, 1)

        self.tool_change_mode_cb = QComboBox(self.jobs_machine_settings_tab_scroll)
        self.tool_change_mode_cb.setObjectName(u"tool_change_mode_cb")
        sizePolicy3.setHeightForWidth(self.tool_change_mode_cb.sizePolicy().hasHeightForWidth())
        self.tool_change_mode_cb.setSizePolicy(sizePolicy3)
        self.tool_change_mode_cb.setMinimumSize(QSize(80, 20))
        self.tool_change_mode_cb.setMaximumSize(QSize(80, 16777215))
        self.tool_change_mode_cb.setFont(font)
        self.tool_change_mode_cb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_change_mode_cb, 5, 1, 1, 1)

        self.tool_setter_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_setter_la.setObjectName(u"tool_setter_la")
        sizePolicy3.setHeightForWidth(self.tool_setter_la.sizePolicy().hasHeightForWidth())
        self.tool_setter_la.setSizePolicy(sizePolicy3)
        self.tool_setter_la.setMinimumSize(QSize(160, 20))
        self.tool_setter_la.setMaximumSize(QSize(160, 16777215))
        self.tool_setter_la.setFont(font)
        self.tool_setter_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_setter_la, 6, 0, 1, 1)

        self.tool_setter_x_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_setter_x_dsb.setObjectName(u"tool_setter_x_dsb")
        sizePolicy3.setHeightForWidth(self.tool_setter_x_dsb.sizePolicy().hasHeightForWidth())
        self.tool_setter_x_dsb.setSizePolicy(sizePolicy3)
        self.tool_setter_x_dsb.setMinimumSize(QSize(80, 20))
        self.tool_setter_x_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_setter_x_dsb.setFont(font)
        self.tool_setter_x_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_setter_x_dsb.setMinimum(-1000.000000000000000)
        self.tool_setter_x_dsb.setMaximum(1000.000000000000000)
        self.tool_setter_x_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_setter_x_dsb, 6, 1, 1, 1)

        self.tool_setter_y_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_setter_y_dsb.setObjectName(u"tool_setter_y_dsb")
        sizePolicy3.setHeightForWidth(self.tool_setter_y_dsb.sizePolicy().hasHeightForWidth())
        self.tool_setter_y_dsb.setSizePolicy(sizePolicy3)
        self.tool_setter_y_dsb.setMinimumSize(QSize(80, 20))
        self.tool_setter_y_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_setter_y_dsb.setFont(font)
        self.tool_setter_y_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_setter_y_dsb.setMinimum(-1000.000000000000000)
        self.tool_setter_y_dsb.setMaximum(1000.000000000000000)
        self.tool_setter_y_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_setter_y_dsb, 6, 2, 1, 1)

        self.tool_setter_wpos_chb = QCheckBox(self.jobs_machine_settings_tab_scroll)
        self.tool_setter_wpos_chb.setObjectName(u"tool_setter_wpos_chb")
        sizePolicy3.setHeightForWidth(self.tool_setter_wpos_chb.sizePolicy().hasHeightForWidth())
        self.tool_setter_wpos_chb.setSizePolicy(sizePolicy3)
        self.tool_setter_wpos_chb.setMinimumSize(QSize(150, 20))
        self.tool_setter_wpos_chb.setMaximumSize(QSize(150, 20))
        self.tool_setter_wpos_chb.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.tool_setter_wpos_chb.setAutoFillBackground(True)

        self.gridLayout_tool_change.addWidget(self.tool_setter_wpos_chb, 6, 4, 1, 1)

        self.safe_z_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.safe_z_la.setObjectName(u"safe_z_la")
        sizePolicy3.setHeightForWidth(self.safe_z_la.sizePolicy().hasHeightForWidth())
        self.safe_z_la.setSizePolicy(sizePolicy3)
        self.safe_z_la.setMinimumSize(QSize(160, 20))
        self.safe_z_la.setMaximumSize(QSize(160, 16777215))
        self.safe_z_la.setFont(font)
        self.safe_z_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.safe_z_la, 7, 0, 1, 1)

        self.safe_z_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.safe_z_dsb.setObjectName(u"safe_z_dsb")
        sizePolicy3.setHeightForWidth(self.safe_z_dsb.sizePolicy().hasHeightForWidth())
        self.safe_z_dsb.setSizePolicy(sizePolicy3)
        self.safe_z_dsb.setMinimumSize(QSize(80, 20))
        self.safe_z_dsb.setMaximumSize(QSize(80, 16777215))
        self.safe_z_dsb.setFont(font)
        self.safe_z_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.safe_z_dsb.setMinimum(-1000.000000000000000)
        self.safe_z_dsb.setMaximum(1000.000000000000000)
        self.safe_z_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.safe_z_dsb, 7, 3, 1, 1)

        self.tool_probe_backoff_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_backoff_la.setObjectName(u"tool_probe_backoff_la")
        sizePolicy3.setHeightForWidth(self.tool_probe_backoff_la.sizePolicy().hasHeightForWidth())
        self.tool_probe_backoff_la.setSizePolicy(sizePolicy3)
        self.tool_probe_backoff_la.setMinimumSize(QSize(160, 20))
        self.tool_probe_backoff_la.setMaximumSize(QSize(160, 16777215))
        self.tool_probe_backoff_la.setFont(font)
        self.tool_probe_backoff_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_probe_backoff_la, 8, 0, 1, 1)

        self.tool_probe_backoff_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.tool_probe_backoff_dsb.setObjectName(u"tool_probe_backoff_dsb")
        sizePolicy3.setHeightForWidth(self.tool_probe_backoff_dsb.sizePolicy().hasHeightForWidth())
        self.tool_probe_backoff_dsb.setSizePolicy(sizePolicy3)
        self.tool_probe_backoff_dsb.setMinimumSize(QSize(80, 20))
        self.tool_probe_backoff_dsb.setMaximumSize(QSize(80, 16777215))
        self.tool_probe_backoff_dsb.setFont(font)
        self.tool_probe_backoff_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.tool_probe_backoff_dsb.setMinimum(0.100000000000000)
        self.tool_probe_backoff_dsb.setMaximum(20.000000000000000)
        self.tool_probe_backoff_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.tool_probe_backoff_dsb, 8, 1, 1, 1)

        self.spindle_stop_dwell_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.spindle_stop_dwell_la.setObjectName(u"spindle_stop_dwell_la")
        sizePolicy3.setHeightForWidth(self.spindle_stop_dwell_la.sizePolicy().hasHeightForWidth())
        self.spindle_stop_dwell_la.setSizePolicy(sizePolicy3)
        self.spindle_stop_dwell_la.setMinimumSize(QSize(160, 20))
        self.spindle_stop_dwell_la.setMaximumSize(QSize(160, 16777215))
        self.spindle_stop_dwell_la.setFont(font)
        self.spindle_stop_dwell_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.spindle_stop_dwell_la, 9, 0, 1, 1)

        self.spindle_stop_dwell_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.spindle_stop_dwell_dsb.setObjectName(u"spindle_stop_dwell_dsb")
        sizePolicy3.setHeightForWidth(self.spindle_stop_dwell_dsb.sizePolicy().hasHeightForWidth())
        self.spindle_stop_dwell_dsb.setSizePolicy(sizePolicy3)
        self.spindle_stop_dwell_dsb.setMinimumSize(QSize(80, 20))
        self.spindle_stop_dwell_dsb.setMaximumSize(QSize(80, 16777215))
        self.spindle_stop_dwell_dsb.setFont(font)
        self.spindle_stop_dwell_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spindle_stop_dwell_dsb.setMinimum(0.000000000000000)
        self.spindle_stop_dwell_dsb.setMaximum(10.000000000000000)
        self.spindle_stop_dwell_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_tool_change.addWidget(self.spindle_stop_dwell_dsb, 9, 1, 1, 1)

        self.spindle_restart_delay_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.spindle_restart_delay_la.setObjectName(u"spindle_restart_delay_la")
        sizePolicy3.setHeightForWidth(self.spindle_restart_delay_la.sizePolicy().hasHeightForWidth())
        self.spindle_restart_delay_la.setSizePolicy(sizePolicy3)
        self.spindle_restart_delay_la.setMinimumSize(QSize(160, 20))
        self.spindle_restart_delay_la.setMaximumSize(QSize(160, 16777215))
        self.spindle_restart_delay_la.setFont(font)
        self.spindle_restart_delay_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.spindle_restart_delay_la, 10, 0, 1, 1)

        self.spindle_restart_delay_dsb = QDoubleSpinBox(self.jobs_machine_settings_tab_scroll)
        self.spindle_restart_delay_dsb.setObjectName(u"spindle_restart_delay_dsb")
        sizePolicy3.setHeightForWidth(self.spindle_restart_delay_dsb.sizePolicy().hasHeightForWidth())
        self.spindle_restart_delay_dsb.setSizePolicy(sizePolicy3)
        self.spindle_restart_delay_dsb.setMinimumSize(QSize(80, 20))
        self.spindle_restart_delay_dsb.setMaximumSize(QSize(80, 16777215))
        self.spindle_restart_delay_dsb.setFont(font)
        self.spindle_restart_delay_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.spindle_restart_delay_dsb.setMinimum(1.000000000000000)
        self.spindle_restart_delay_dsb.setMaximum(30.000000000000000)
        self.spindle_restart_delay_dsb.setSingleStep(0.500000000000000)
        self.spindle_restart_delay_dsb.setValue(4.000000000000000)

        self.gridLayout_tool_change.addWidget(self.spindle_restart_delay_dsb, 10, 1, 1, 1)

        self.tool_change_homing_warning_la = QLabel(self.jobs_machine_settings_tab_scroll)
        self.tool_change_homing_warning_la.setObjectName(u"tool_change_homing_warning_la")
        sizePolicy3.setHeightForWidth(self.tool_change_homing_warning_la.sizePolicy().hasHeightForWidth())
        self.tool_change_homing_warning_la.setSizePolicy(sizePolicy3)
        self.tool_change_homing_warning_la.setMinimumSize(QSize(160, 20))
        self.tool_change_homing_warning_la.setMaximumSize(QSize(160, 16777215))
        self.tool_change_homing_warning_la.setFont(font)
        self.tool_change_homing_warning_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_tool_change.addWidget(self.tool_change_homing_warning_la, 11, 0, 1, 1)

        self.tool_change_homing_warning_chb = QCheckBox(self.jobs_machine_settings_tab_scroll)
        self.tool_change_homing_warning_chb.setObjectName(u"tool_change_homing_warning_chb")
        sizePolicy3.setHeightForWidth(self.tool_change_homing_warning_chb.sizePolicy().hasHeightForWidth())
        self.tool_change_homing_warning_chb.setSizePolicy(sizePolicy3)

        self.gridLayout_tool_change.addWidget(self.tool_change_homing_warning_chb, 11, 1, 1, 1)


        self.verticalLayout_tool_change.addLayout(self.gridLayout_tool_change)


        self.gridLayout_13.addLayout(self.verticalLayout_tool_change, 25, 0, 1, 1)

        self.verticalSpacer_tool_change = QSpacerItem(20, 10, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout_13.addItem(self.verticalSpacer_tool_change, 26, 0, 1, 1)

        self.jobs_machine_settings_tab.setWidget(self.jobs_machine_settings_tab_scroll)
        self.settings_sub_tab.addTab(self.jobs_machine_settings_tab, "")
        self.alignment_settings_tab = QWidget()
        self.alignment_settings_tab.setObjectName(u"alignment_settings_tab")
        self.horizontalLayout_24 = QHBoxLayout(self.alignment_settings_tab)
        self.horizontalLayout_24.setObjectName(u"horizontalLayout_24")
        self.verticalLayout_15 = QVBoxLayout()
        self.verticalLayout_15.setObjectName(u"verticalLayout_15")
        self.line_21 = QFrame(self.alignment_settings_tab)
        self.line_21.setObjectName(u"line_21")
        self.line_21.setFrameShape(QFrame.Shape.HLine)
        self.line_21.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_15.addWidget(self.line_21)

        self.alignment_drill_section_la = QLabel(self.alignment_settings_tab)
        self.alignment_drill_section_la.setObjectName(u"alignment_drill_section_la")
        self.alignment_drill_section_la.setFont(font4)

        self.verticalLayout_15.addWidget(self.alignment_drill_section_la)

        self.line_22 = QFrame(self.alignment_settings_tab)
        self.line_22.setObjectName(u"line_22")
        self.line_22.setFrameShape(QFrame.Shape.HLine)
        self.line_22.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_15.addWidget(self.line_22)

        self.horizontalLayout_25 = QHBoxLayout()
        self.horizontalLayout_25.setObjectName(u"horizontalLayout_25")
        self.allignment_drill_diameter_la = QLabel(self.alignment_settings_tab)
        self.allignment_drill_diameter_la.setObjectName(u"allignment_drill_diameter_la")
        sizePolicy3.setHeightForWidth(self.allignment_drill_diameter_la.sizePolicy().hasHeightForWidth())
        self.allignment_drill_diameter_la.setSizePolicy(sizePolicy3)
        self.allignment_drill_diameter_la.setMinimumSize(QSize(200, 0))
        self.allignment_drill_diameter_la.setMaximumSize(QSize(130, 16777215))
        self.allignment_drill_diameter_la.setFont(font)
        self.allignment_drill_diameter_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.horizontalLayout_25.addWidget(self.allignment_drill_diameter_la)

        self.alignment_drill_diameter_dsb = QDoubleSpinBox(self.alignment_settings_tab)
        self.alignment_drill_diameter_dsb.setObjectName(u"alignment_drill_diameter_dsb")
        sizePolicy3.setHeightForWidth(self.alignment_drill_diameter_dsb.sizePolicy().hasHeightForWidth())
        self.alignment_drill_diameter_dsb.setSizePolicy(sizePolicy3)
        self.alignment_drill_diameter_dsb.setMinimumSize(QSize(252, 0))
        self.alignment_drill_diameter_dsb.setMaximumSize(QSize(252, 16777215))
        self.alignment_drill_diameter_dsb.setFont(font)
        self.alignment_drill_diameter_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.alignment_drill_diameter_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.alignment_drill_diameter_dsb.setMaximum(100000.000000000000000)
        self.alignment_drill_diameter_dsb.setSingleStep(1.000000000000000)

        self.horizontalLayout_25.addWidget(self.alignment_drill_diameter_dsb)


        self.verticalLayout_15.addLayout(self.horizontalLayout_25)

        self.verticalSpacer_10 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_15.addItem(self.verticalSpacer_10)

        self.line_23 = QFrame(self.alignment_settings_tab)
        self.line_23.setObjectName(u"line_23")
        self.line_23.setFrameShape(QFrame.Shape.HLine)
        self.line_23.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_15.addWidget(self.line_23)

        self.alignment_camera_tool_offset_section_la = QLabel(self.alignment_settings_tab)
        self.alignment_camera_tool_offset_section_la.setObjectName(u"alignment_camera_tool_offset_section_la")
        self.alignment_camera_tool_offset_section_la.setFont(font4)

        self.verticalLayout_15.addWidget(self.alignment_camera_tool_offset_section_la)

        self.line_24 = QFrame(self.alignment_settings_tab)
        self.line_24.setObjectName(u"line_24")
        self.line_24.setFrameShape(QFrame.Shape.HLine)
        self.line_24.setFrameShadow(QFrame.Shadow.Sunken)

        self.verticalLayout_15.addWidget(self.line_24)

        self.gridLayout_17 = QGridLayout()
        self.gridLayout_17.setObjectName(u"gridLayout_17")
        self.gridLayout_17.setSizeConstraint(QLayout.SizeConstraint.SetDefaultConstraint)
        self.x_tool_camera_offset_dsb = QDoubleSpinBox(self.alignment_settings_tab)
        self.x_tool_camera_offset_dsb.setObjectName(u"x_tool_camera_offset_dsb")
        sizePolicy3.setHeightForWidth(self.x_tool_camera_offset_dsb.sizePolicy().hasHeightForWidth())
        self.x_tool_camera_offset_dsb.setSizePolicy(sizePolicy3)
        self.x_tool_camera_offset_dsb.setMinimumSize(QSize(80, 20))
        self.x_tool_camera_offset_dsb.setMaximumSize(QSize(80, 16777215))
        self.x_tool_camera_offset_dsb.setFont(font)
        self.x_tool_camera_offset_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.x_tool_camera_offset_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.x_tool_camera_offset_dsb.setMinimum(-1000.000000000000000)
        self.x_tool_camera_offset_dsb.setMaximum(1000.000000000000000)
        self.x_tool_camera_offset_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_17.addWidget(self.x_tool_camera_offset_dsb, 0, 1, 1, 1)

        self.y_tool_camera_offset_dsb = QDoubleSpinBox(self.alignment_settings_tab)
        self.y_tool_camera_offset_dsb.setObjectName(u"y_tool_camera_offset_dsb")
        sizePolicy3.setHeightForWidth(self.y_tool_camera_offset_dsb.sizePolicy().hasHeightForWidth())
        self.y_tool_camera_offset_dsb.setSizePolicy(sizePolicy3)
        self.y_tool_camera_offset_dsb.setMinimumSize(QSize(80, 20))
        self.y_tool_camera_offset_dsb.setMaximumSize(QSize(80, 16777215))
        self.y_tool_camera_offset_dsb.setFont(font)
        self.y_tool_camera_offset_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.y_tool_camera_offset_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.y_tool_camera_offset_dsb.setMinimum(-1000.000000000000000)
        self.y_tool_camera_offset_dsb.setMaximum(1000.000000000000000)
        self.y_tool_camera_offset_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_17.addWidget(self.y_tool_camera_offset_dsb, 0, 2, 1, 1)

        self.get_tool_camera_offset_pb = QPushButton(self.alignment_settings_tab)
        self.get_tool_camera_offset_pb.setObjectName(u"get_tool_camera_offset_pb")
        sizePolicy3.setHeightForWidth(self.get_tool_camera_offset_pb.sizePolicy().hasHeightForWidth())
        self.get_tool_camera_offset_pb.setSizePolicy(sizePolicy3)
        self.get_tool_camera_offset_pb.setMinimumSize(QSize(150, 20))
        self.get_tool_camera_offset_pb.setMaximumSize(QSize(180, 20))
        self.get_tool_camera_offset_pb.setFont(font)
        self.get_tool_camera_offset_pb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_17.addWidget(self.get_tool_camera_offset_pb, 0, 4, 1, 1)

        self.tool_camera_offset_la = QLabel(self.alignment_settings_tab)
        self.tool_camera_offset_la.setObjectName(u"tool_camera_offset_la")
        sizePolicy3.setHeightForWidth(self.tool_camera_offset_la.sizePolicy().hasHeightForWidth())
        self.tool_camera_offset_la.setSizePolicy(sizePolicy3)
        self.tool_camera_offset_la.setMinimumSize(QSize(130, 20))
        self.tool_camera_offset_la.setMaximumSize(QSize(130, 16777215))
        self.tool_camera_offset_la.setFont(font)
        self.tool_camera_offset_la.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))

        self.gridLayout_17.addWidget(self.tool_camera_offset_la, 0, 0, 1, 1)

        self.flip_cam_h_chb = QCheckBox(self.alignment_settings_tab)
        self.flip_cam_h_chb.setObjectName(u"flip_cam_h_chb")
        sizePolicy2.setHeightForWidth(self.flip_cam_h_chb.sizePolicy().hasHeightForWidth())
        self.flip_cam_h_chb.setSizePolicy(sizePolicy2)
        self.flip_cam_h_chb.setMinimumSize(QSize(150, 0))
        self.flip_cam_h_chb.setMaximumSize(QSize(16777215, 16777215))
        self.flip_cam_h_chb.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        self.gridLayout_17.addWidget(self.flip_cam_h_chb, 4, 2, 1, 1, Qt.AlignmentFlag.AlignHCenter)

        self.flip_cam_v_chb = QCheckBox(self.alignment_settings_tab)
        self.flip_cam_v_chb.setObjectName(u"flip_cam_v_chb")
        sizePolicy2.setHeightForWidth(self.flip_cam_v_chb.sizePolicy().hasHeightForWidth())
        self.flip_cam_v_chb.setSizePolicy(sizePolicy2)
        self.flip_cam_v_chb.setMinimumSize(QSize(150, 0))
        self.flip_cam_v_chb.setMaximumSize(QSize(16777215, 16777215))
        self.flip_cam_v_chb.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        self.gridLayout_17.addWidget(self.flip_cam_v_chb, 5, 2, 1, 1)

        self.flip_cam_h_la = QLabel(self.alignment_settings_tab)
        self.flip_cam_h_la.setObjectName(u"flip_cam_h_la")

        self.gridLayout_17.addWidget(self.flip_cam_h_la, 4, 0, 1, 2)

        self.flip_cam_v_la = QLabel(self.alignment_settings_tab)
        self.flip_cam_v_la.setObjectName(u"flip_cam_v_la")

        self.gridLayout_17.addWidget(self.flip_cam_v_la, 5, 0, 1, 2)

        self.rotate_cam_la = QLabel(self.alignment_settings_tab)
        self.rotate_cam_la.setObjectName(u"rotate_cam_la")

        self.gridLayout_17.addWidget(self.rotate_cam_la, 1, 0, 1, 2)

        self.camera_rotation_dsb = QDoubleSpinBox(self.alignment_settings_tab)
        self.camera_rotation_dsb.setObjectName(u"camera_rotation_dsb")
        sizePolicy3.setHeightForWidth(self.camera_rotation_dsb.sizePolicy().hasHeightForWidth())
        self.camera_rotation_dsb.setSizePolicy(sizePolicy3)
        self.camera_rotation_dsb.setMinimumSize(QSize(80, 20))
        self.camera_rotation_dsb.setMaximumSize(QSize(80, 16777215))
        self.camera_rotation_dsb.setFont(font)
        self.camera_rotation_dsb.setLocale(QLocale(QLocale.English, QLocale.UnitedKingdom))
        self.camera_rotation_dsb.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)
        self.camera_rotation_dsb.setMinimum(-180.000000000000000)
        self.camera_rotation_dsb.setMaximum(180.000000000000000)
        self.camera_rotation_dsb.setSingleStep(0.100000000000000)

        self.gridLayout_17.addWidget(self.camera_rotation_dsb, 1, 2, 1, 1)


        self.verticalLayout_15.addLayout(self.gridLayout_17)

        self.verticalSpacer_11 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_15.addItem(self.verticalSpacer_11)


        self.horizontalLayout_24.addLayout(self.verticalLayout_15)

        self.horizontalSpacer_18 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_24.addItem(self.horizontalSpacer_18)

        self.horizontalSpacer_12 = QSpacerItem(623, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_24.addItem(self.horizontalSpacer_12)

        self.settings_sub_tab.addTab(self.alignment_settings_tab, "")

        self.verticalLayout_12.addWidget(self.settings_sub_tab)

        self.horizontalLayout_16 = QHBoxLayout()
        self.horizontalLayout_16.setObjectName(u"horizontalLayout_16")
        self.horizontalSpacer_11 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_16.addItem(self.horizontalSpacer_11)

        self.restore_settings_preferences_pb = QPushButton(self.settings_tab)
        self.restore_settings_preferences_pb.setObjectName(u"restore_settings_preferences_pb")

        self.horizontalLayout_16.addWidget(self.restore_settings_preferences_pb)

        self.save_settings_preferences_pb = QPushButton(self.settings_tab)
        self.save_settings_preferences_pb.setObjectName(u"save_settings_preferences_pb")

        self.horizontalLayout_16.addWidget(self.save_settings_preferences_pb)

        self.horizontalSpacer_5 = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.horizontalLayout_16.addItem(self.horizontalSpacer_5)


        self.verticalLayout_12.addLayout(self.horizontalLayout_16)

        self.verticalLayout_12.setStretch(0, 1)
        self.main_tab_widget.addTab(self.settings_tab, "")

        self.verticalLayout_6.addWidget(self.main_tab_widget)

        self.logging_plain_te = LogConsole(self.central_widget)
        self.logging_plain_te.setObjectName(u"logging_plain_te")
        sizePolicy11.setHeightForWidth(self.logging_plain_te.sizePolicy().hasHeightForWidth())
        self.logging_plain_te.setSizePolicy(sizePolicy11)
        self.logging_plain_te.setMinimumSize(QSize(0, 34))
        self.logging_plain_te.setReadOnly(True)
        self.logging_plain_te.setMaximumBlockCount(20000)

        self.verticalLayout_6.addWidget(self.logging_plain_te)

        MainWindow.setCentralWidget(self.central_widget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1160, 33))
        self.menuFile = QMenu(self.menubar)
        self.menuFile.setObjectName(u"menuFile")
        self.menuFile.setFont(font)
        self.menuConsole = QMenu(self.menubar)
        self.menuConsole.setObjectName(u"menuConsole")
        self.menu_set_level = QMenu(self.menuConsole)
        self.menu_set_level.setObjectName(u"menu_set_level")
        self.menu_set_level.setInputMethodHints(Qt.InputMethodHint.ImhNone)
        self.menuAbout = QMenu(self.menubar)
        self.menuAbout.setObjectName(u"menuAbout")
        self.menuStyle = QMenu(self.menubar)
        self.menuStyle.setObjectName(u"menuStyle")
        MainWindow.setMenuBar(self.menubar)
        self.status_bar = QStatusBar(MainWindow)
        self.status_bar.setObjectName(u"status_bar")
        MainWindow.setStatusBar(self.status_bar)
        QWidget.setTabOrder(self.main_tab_widget, self.prepare_widget)
        QWidget.setTabOrder(self.prepare_widget, self.top_file_le)
        QWidget.setTabOrder(self.top_file_le, self.top_load_pb)
        QWidget.setTabOrder(self.top_load_pb, self.top_view_chb)
        QWidget.setTabOrder(self.top_view_chb, self.bottom_file_le)
        QWidget.setTabOrder(self.bottom_file_le, self.bottom_load_pb)
        QWidget.setTabOrder(self.bottom_load_pb, self.bottom_view_chb)
        QWidget.setTabOrder(self.bottom_view_chb, self.profile_file_le)
        QWidget.setTabOrder(self.profile_file_le, self.profile_load_pb)
        QWidget.setTabOrder(self.profile_load_pb, self.profile_view_chb)
        QWidget.setTabOrder(self.profile_view_chb, self.drill_file_le)
        QWidget.setTabOrder(self.drill_file_le, self.drill_load_pb)
        QWidget.setTabOrder(self.drill_load_pb, self.drill_view_chb)
        QWidget.setTabOrder(self.drill_view_chb, self.no_copper_1_le)
        QWidget.setTabOrder(self.no_copper_1_le, self.no_copper_1_pb)
        QWidget.setTabOrder(self.no_copper_1_pb, self.no_copper_1_chb)
        QWidget.setTabOrder(self.no_copper_1_chb, self.no_copper_2_le)
        QWidget.setTabOrder(self.no_copper_2_le, self.no_copper_2_pb)
        QWidget.setTabOrder(self.no_copper_2_pb, self.no_copper_2_chb)
        QWidget.setTabOrder(self.no_copper_2_chb, self.clear_views_pb)
        QWidget.setTabOrder(self.clear_views_pb, self.all_view_chb)
        QWidget.setTabOrder(self.all_view_chb, self.layer_choice_cb)
        QWidget.setTabOrder(self.layer_choice_cb, self.bottom_tool_diameter_dsb)
        QWidget.setTabOrder(self.bottom_tool_diameter_dsb, self.bottom_n_passes_sb)
        QWidget.setTabOrder(self.bottom_n_passes_sb, self.bottom_overlap_dsb)
        QWidget.setTabOrder(self.bottom_overlap_dsb, self.bottom_cut_z_dsb)
        QWidget.setTabOrder(self.bottom_cut_z_dsb, self.bottom_travel_z_dsb)
        QWidget.setTabOrder(self.bottom_travel_z_dsb, self.bottom_spindle_speed_dsb)
        QWidget.setTabOrder(self.bottom_spindle_speed_dsb, self.bottom_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.bottom_xy_feed_rate_dsb, self.bottom_z_feed_rate_dsb)
        QWidget.setTabOrder(self.bottom_z_feed_rate_dsb, self.bottom_generate_job_pb)
        QWidget.setTabOrder(self.bottom_generate_job_pb, self.top_tool_diameter_dsb)
        QWidget.setTabOrder(self.top_tool_diameter_dsb, self.top_n_passes_sb)
        QWidget.setTabOrder(self.top_n_passes_sb, self.top_overlap_dsb)
        QWidget.setTabOrder(self.top_overlap_dsb, self.top_cut_z_dsb)
        QWidget.setTabOrder(self.top_cut_z_dsb, self.top_travel_z_dsb)
        QWidget.setTabOrder(self.top_travel_z_dsb, self.top_spindle_speed_dsb)
        QWidget.setTabOrder(self.top_spindle_speed_dsb, self.top_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.top_xy_feed_rate_dsb, self.top_z_feed_rate_dsb)
        QWidget.setTabOrder(self.top_z_feed_rate_dsb, self.top_generate_job_pb)
        QWidget.setTabOrder(self.top_generate_job_pb, self.profile_tool_diameter_dsb)
        QWidget.setTabOrder(self.profile_tool_diameter_dsb, self.profile_margin_dsb)
        QWidget.setTabOrder(self.profile_margin_dsb, self.profile_multi_depth_chb)
        QWidget.setTabOrder(self.profile_multi_depth_chb, self.profile_depth_pass_dsb)
        QWidget.setTabOrder(self.profile_depth_pass_dsb, self.profile_cut_z_dsb)
        QWidget.setTabOrder(self.profile_cut_z_dsb, self.profile_travel_z_dsb)
        QWidget.setTabOrder(self.profile_travel_z_dsb, self.profile_spindle_speed_dsb)
        QWidget.setTabOrder(self.profile_spindle_speed_dsb, self.profile_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.profile_xy_feed_rate_dsb, self.profile_z_feed_rate_dsb)
        QWidget.setTabOrder(self.profile_z_feed_rate_dsb, self.profile_taps_layout_cb)
        QWidget.setTabOrder(self.profile_taps_layout_cb, self.profile_tap_size_dsb)
        QWidget.setTabOrder(self.profile_tap_size_dsb, self.profile_generate_job_pb)
        QWidget.setTabOrder(self.profile_generate_job_pb, self.drill_tw)
        QWidget.setTabOrder(self.drill_tw, self.add_drill_tool_tb)
        QWidget.setTabOrder(self.add_drill_tool_tb, self.remove_drill_tool_tb)
        QWidget.setTabOrder(self.remove_drill_tool_tb, self.drill_milling_tool_chb)
        QWidget.setTabOrder(self.drill_milling_tool_chb, self.drill_milling_tool_diameter_dsb)
        QWidget.setTabOrder(self.drill_milling_tool_diameter_dsb, self.drill_cut_z_dsb)
        QWidget.setTabOrder(self.drill_cut_z_dsb, self.drill_travel_z_dsb)
        QWidget.setTabOrder(self.drill_travel_z_dsb, self.drill_spindle_speed_dsb)
        QWidget.setTabOrder(self.drill_spindle_speed_dsb, self.drill_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.drill_xy_feed_rate_dsb, self.drill_z_feed_rate_dsb)
        QWidget.setTabOrder(self.drill_z_feed_rate_dsb, self.drill_generate_job_pb)
        QWidget.setTabOrder(self.drill_generate_job_pb, self.nc_top_tool_diameter_dsb)
        QWidget.setTabOrder(self.nc_top_tool_diameter_dsb, self.nc_top_overlap_dsb)
        QWidget.setTabOrder(self.nc_top_overlap_dsb, self.nc_top_cut_z_dsb)
        QWidget.setTabOrder(self.nc_top_cut_z_dsb, self.nc_top_travel_z_dsb)
        QWidget.setTabOrder(self.nc_top_travel_z_dsb, self.nc_top_spindle_speed_dsb)
        QWidget.setTabOrder(self.nc_top_spindle_speed_dsb, self.nc_top_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.nc_top_xy_feed_rate_dsb, self.nc_top_z_feed_rate_dsb)
        QWidget.setTabOrder(self.nc_top_z_feed_rate_dsb, self.nc_top_generate_pb)
        QWidget.setTabOrder(self.nc_top_generate_pb, self.nc_bottom_tool_diameter_dsb)
        QWidget.setTabOrder(self.nc_bottom_tool_diameter_dsb, self.nc_bottom_overlap_dsb)
        QWidget.setTabOrder(self.nc_bottom_overlap_dsb, self.nc_bottom_cut_z_dsb)
        QWidget.setTabOrder(self.nc_bottom_cut_z_dsb, self.nc_bottom_travel_z_dsb)
        QWidget.setTabOrder(self.nc_bottom_travel_z_dsb, self.nc_bottom_spindle_speed_dsb)
        QWidget.setTabOrder(self.nc_bottom_spindle_speed_dsb, self.nc_bottom_xy_feed_rate_dsb)
        QWidget.setTabOrder(self.nc_bottom_xy_feed_rate_dsb, self.nc_bottom_z_feed_rate_dsb)
        QWidget.setTabOrder(self.nc_bottom_z_feed_rate_dsb, self.nc_bottom_generate_pb)
        QWidget.setTabOrder(self.nc_bottom_generate_pb, self.logging_plain_te)

        self.menubar.addAction(self.menuFile.menuAction())
        self.menubar.addAction(self.menuConsole.menuAction())
        self.menubar.addAction(self.menuStyle.menuAction())
        self.menubar.addAction(self.menuAbout.menuAction())
        self.menuFile.addAction(self.actionHide_Show_Align_Tab)
        self.menuFile.addAction(self.actionSettings_Preferences)
        self.menuFile.addAction(self.actionSave_Settings)
        self.menuFile.addSeparator()
        self.menuConsole.addAction(self.actionHide_Show_Console)
        self.menuConsole.addAction(self.menu_set_level.menuAction())
        self.menuConsole.addAction(self.action_console_detach)
        self.menuConsole.addAction(self.action_console_search)
        self.menuConsole.addSeparator()
        self.menuConsole.addAction(self.action_console_zoom_in)
        self.menuConsole.addAction(self.action_console_zoom_out)
        self.menuConsole.addAction(self.action_console_reset_zoom)
        self.menu_set_level.addAction(self.action_critical)
        self.menu_set_level.addAction(self.action_error)
        self.menu_set_level.addAction(self.action_warning)
        self.menu_set_level.addAction(self.action_info)
        self.menu_set_level.addAction(self.action_debug)
        self.menuAbout.addAction(self.actionAbout)
        self.menuStyle.addAction(self.actionDark)
        self.menuStyle.addAction(self.actionLight)

        self.retranslateUi(MainWindow)

        self.main_tab_widget.setCurrentIndex(1)
        self.prepare_widget.setCurrentIndex(0)
        self.jobs_sw.setCurrentIndex(0)
        self.ctrl_tab_widget.setCurrentIndex(1)
        self.jog_probe_tab_widget.setCurrentIndex(1)
        self.z_step_cb.setCurrentIndex(3)
        self.xy_step_cb.setCurrentIndex(3)
        self.z_step_cb_2.setCurrentIndex(3)
        self.xy_step_cb_2.setCurrentIndex(3)
        self.settings_sub_tab.setCurrentIndex(2)


        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"TheAntFarm", None))
        self.actionHide_Show_Console.setText(QCoreApplication.translate("MainWindow", u"Hide/Show Console", None))
#if QT_CONFIG(shortcut)
        self.actionHide_Show_Console.setShortcut(QCoreApplication.translate("MainWindow", u"F4", None))
#endif // QT_CONFIG(shortcut)
        self.action_console_detach.setText(QCoreApplication.translate("MainWindow", u"Detach Console", None))
        self.action_console_detach.setIconText(QCoreApplication.translate("MainWindow", u"Detach", None))
#if QT_CONFIG(tooltip)
        self.action_console_detach.setToolTip(QCoreApplication.translate("MainWindow", u"Move the console to a window of its own (Shift+F4)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(shortcut)
        self.action_console_detach.setShortcut(QCoreApplication.translate("MainWindow", u"Shift+F4", None))
#endif // QT_CONFIG(shortcut)
        self.action_console_search.setText(QCoreApplication.translate("MainWindow", u"Search", None))
#if QT_CONFIG(shortcut)
        self.action_console_search.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+F", None))
#endif // QT_CONFIG(shortcut)
        self.action_console_zoom_in.setText(QCoreApplication.translate("MainWindow", u"Zoom In", None))
#if QT_CONFIG(shortcut)
        self.action_console_zoom_in.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl++", None))
#endif // QT_CONFIG(shortcut)
        self.action_console_zoom_out.setText(QCoreApplication.translate("MainWindow", u"Zoom Out", None))
#if QT_CONFIG(shortcut)
        self.action_console_zoom_out.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+-", None))
#endif // QT_CONFIG(shortcut)
        self.action_console_reset_zoom.setText(QCoreApplication.translate("MainWindow", u"Reset Zoom", None))
#if QT_CONFIG(shortcut)
        self.action_console_reset_zoom.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+0", None))
#endif // QT_CONFIG(shortcut)
        self.actionSettings_Preferences.setText(QCoreApplication.translate("MainWindow", u"Show Settings/Preferences", None))
#if QT_CONFIG(tooltip)
        self.actionSettings_Preferences.setToolTip(QCoreApplication.translate("MainWindow", u"Hide/Show Settings Tab", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.actionSettings_Preferences.setStatusTip(QCoreApplication.translate("MainWindow", u"Hide/Show Settings Tab", None))
#endif // QT_CONFIG(statustip)
#if QT_CONFIG(shortcut)
        self.actionSettings_Preferences.setShortcut(QCoreApplication.translate("MainWindow", u"Shift+P", None))
#endif // QT_CONFIG(shortcut)
        self.actionSave_Settings.setText(QCoreApplication.translate("MainWindow", u"Save Settings", None))
#if QT_CONFIG(shortcut)
        self.actionSave_Settings.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+S", None))
#endif // QT_CONFIG(shortcut)
        self.action_critical.setText(QCoreApplication.translate("MainWindow", u"CRITICAL", None))
        self.action_error.setText(QCoreApplication.translate("MainWindow", u"ERROR", None))
        self.action_warning.setText(QCoreApplication.translate("MainWindow", u"WARNING", None))
        self.action_info.setText(QCoreApplication.translate("MainWindow", u"INFO", None))
        self.action_debug.setText(QCoreApplication.translate("MainWindow", u"DEBUG", None))
        self.actionAbout.setText(QCoreApplication.translate("MainWindow", u"About", None))
#if QT_CONFIG(shortcut)
        self.actionAbout.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+Shift+H", None))
#endif // QT_CONFIG(shortcut)
        self.actionHide_Show_Align_Tab.setText(QCoreApplication.translate("MainWindow", u"Show Align Tab", None))
#if QT_CONFIG(shortcut)
        self.actionHide_Show_Align_Tab.setShortcut(QCoreApplication.translate("MainWindow", u"Shift+A", None))
#endif // QT_CONFIG(shortcut)
        self.actionDark.setText(QCoreApplication.translate("MainWindow", u"Dark", None))
        self.actionLight.setText(QCoreApplication.translate("MainWindow", u"Light", None))
#if QT_CONFIG(tooltip)
        self.no_copper_2_pb.setToolTip(QCoreApplication.translate("MainWindow", u"NO-COPPER BOTTOM load layer button", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.no_copper_2_pb.setStatusTip(QCoreApplication.translate("MainWindow", u"NO-COPPER BOTTOM load layer button", None))
#endif // QT_CONFIG(statustip)
        self.no_copper_2_pb.setText(QCoreApplication.translate("MainWindow", u"NC BOTTOM", None))
        self.no_copper_2_chb.setText("")
        self.view_label.setText(QCoreApplication.translate("MainWindow", u"View", None))
#if QT_CONFIG(tooltip)
        self.no_copper_1_pb.setToolTip(QCoreApplication.translate("MainWindow", u"NO-COPPER TOP load layer button", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.no_copper_1_pb.setStatusTip(QCoreApplication.translate("MainWindow", u"NO-COPPER TOP load layer button", None))
#endif // QT_CONFIG(statustip)
        self.no_copper_1_pb.setText(QCoreApplication.translate("MainWindow", u"NC TOP", None))
        self.bottom_view_chb.setText("")
        self.profile_load_pb.setText(QCoreApplication.translate("MainWindow", u"PROFILE", None))
        self.no_copper_1_chb.setText("")
        self.clear_views_pb.setText(QCoreApplication.translate("MainWindow", u"CLEAR ALL", None))
        self.drill_load_pb.setText(QCoreApplication.translate("MainWindow", u"DRILL", None))
        self.top_load_pb.setText(QCoreApplication.translate("MainWindow", u"TOP", None))
        self.bottom_load_pb.setText(QCoreApplication.translate("MainWindow", u"BOTTOM", None))
        self.drill_view_chb.setText("")
        self.file_path_l.setText(QCoreApplication.translate("MainWindow", u"File Path", None))
        self.all_view_chb.setText("")
        self.profile_view_chb.setText("")
        self.prepare_widget.setTabText(self.prepare_widget.indexOf(self.load_layers_tab), QCoreApplication.translate("MainWindow", u"LOAD LAYERS", None))
        self.label.setText(QCoreApplication.translate("MainWindow", u"Load a valid Layer", None))
        self.top_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Diameter [mm]", None))
        self.top_generate_job_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.top_n_passes_la.setText(QCoreApplication.translate("MainWindow", u"Number of Passes", None))
        self.top_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.top_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.top_overlap_la.setText(QCoreApplication.translate("MainWindow", u"Overlap", None))
        self.top_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.top_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.top_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.bottom_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.bottom_overlap_la.setText(QCoreApplication.translate("MainWindow", u"Overlap", None))
        self.bottom_generate_job_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.bottom_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Diameter [mm]", None))
        self.bottom_n_passes_la.setText(QCoreApplication.translate("MainWindow", u"Number of Passes", None))
        self.bottom_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.bottom_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.bottom_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.bottom_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.profile_depth_pass_la.setText(QCoreApplication.translate("MainWindow", u"Depth per Pass [mm]", None))
        self.profile_taps_layout_la.setText(QCoreApplication.translate("MainWindow", u"Gaps layout", None))
        self.profile_margin_la.setText(QCoreApplication.translate("MainWindow", u"Margin [mm]", None))
        self.profile_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.profile_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.profile_generate_job_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.profile_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Diameter [mm]", None))
        self.profile_multi_depth_chb.setText("")
        self.profile_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.profile_tap_size_la.setText(QCoreApplication.translate("MainWindow", u"Gap size [mm]", None))
        self.profile_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.profile_multi_depth_la.setText(QCoreApplication.translate("MainWindow", u"Multi-depth", None))
        self.profile_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.profile_mirror_la.setText(QCoreApplication.translate("MainWindow", u"Mirror", None))
        self.profile_mirror_chb.setText("")
        self.drill_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.add_drill_tool_tb.setText(QCoreApplication.translate("MainWindow", u"+", None))
        self.drill_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.drill_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.drill_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.drill_milling_tool_la.setText(QCoreApplication.translate("MainWindow", u"Milling Tool", None))
        self.remove_drill_tool_tb.setText(QCoreApplication.translate("MainWindow", u"-", None))
        self.drill_milling_tool_chb.setText("")
        self.drill_optimization_la.setText(QCoreApplication.translate("MainWindow", u"Algorithm", None))
        ___qtablewidgetitem = self.drill_tw.horizontalHeaderItem(0)
        ___qtablewidgetitem.setText(QCoreApplication.translate("MainWindow", u"Bit", None));
        ___qtablewidgetitem1 = self.drill_tw.horizontalHeaderItem(1)
        ___qtablewidgetitem1.setText(QCoreApplication.translate("MainWindow", u"Diameter [mm]", None));
        self.drill_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.drill_milling_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Mill Tool Diameter [mm]", None))
        self.drill_generate_job_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.drill_mirror_la.setText(QCoreApplication.translate("MainWindow", u"Mirror", None))
        self.drill_mirror_chb.setText("")
        self.drill_algo_choice_cb.setItemText(0, QCoreApplication.translate("MainWindow", u"Nearest Insertion (fast)", None))
        self.drill_algo_choice_cb.setItemText(1, QCoreApplication.translate("MainWindow", u"2-opt (optimal)", None))
        self.drill_algo_choice_cb.setItemText(2, QCoreApplication.translate("MainWindow", u"Genetic", None))

        self.nc_top_overlap_la.setText(QCoreApplication.translate("MainWindow", u"Overlap", None))
        self.nc_top_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.nc_top_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.nc_top_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Diameter [mm]", None))
        self.nc_top_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.nc_top_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.nc_top_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.nc_top_generate_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.nc_bottom_travel_z_la.setText(QCoreApplication.translate("MainWindow", u"Travel Z [mm]", None))
        self.nc_bottom_generate_pb.setText(QCoreApplication.translate("MainWindow", u"Generate Job", None))
        self.nc_bottom_spindle_speed_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Speed", None))
        self.nc_bottom_cut_z_la.setText(QCoreApplication.translate("MainWindow", u"Cut Z [mm]", None))
        self.nc_bottom_overlap_la.setText(QCoreApplication.translate("MainWindow", u"Overlap", None))
        self.nc_bottom_tool_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Diameter [mm]", None))
        self.nc_bottom_z_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"Z Feed Rate [mm/min]", None))
        self.nc_bottom_xy_feed_rate_la.setText(QCoreApplication.translate("MainWindow", u"XY Feed Rate [mm/min]", None))
        self.prepare_widget.setTabText(self.prepare_widget.indexOf(self.create_job_tab), QCoreApplication.translate("MainWindow", u"CREATE JOB", None))
        self.top_view_pb.setText(QCoreApplication.translate("MainWindow", u"Top View", None))
        self.bottom_view_pb.setText(QCoreApplication.translate("MainWindow", u"Bottom View", None))
        self.main_tab_widget.setTabText(self.main_tab_widget.indexOf(self.view_tab), QCoreApplication.translate("MainWindow", u"VIEW", None))
        ___qtablewidgetitem2 = self.gcode_tw.horizontalHeaderItem(0)
        ___qtablewidgetitem2.setText(QCoreApplication.translate("MainWindow", u"File Path", None));
        ___qtablewidgetitem3 = self.gcode_tw.horizontalHeaderItem(1)
        ___qtablewidgetitem3.setText(QCoreApplication.translate("MainWindow", u"Select", None));
#if QT_CONFIG(tooltip)
        self.upload_temp_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Add generated G-code", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.upload_temp_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Reload gcode files generated.", None))
#endif // QT_CONFIG(statustip)
        self.upload_temp_tb.setText(QCoreApplication.translate("MainWindow", u"...", None))
#if QT_CONFIG(tooltip)
        self.open_gcode_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Open G-code files", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.open_gcode_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Load gcode files.", None))
#endif // QT_CONFIG(statustip)
        self.open_gcode_tb.setText(QCoreApplication.translate("MainWindow", u"...", None))
#if QT_CONFIG(shortcut)
        self.open_gcode_tb.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+G", None))
#endif // QT_CONFIG(shortcut)
#if QT_CONFIG(tooltip)
        self.remove_gcode_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Remove selected", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.remove_gcode_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Remove gcode files.", None))
#endif // QT_CONFIG(statustip)
        self.remove_gcode_tb.setText(QCoreApplication.translate("MainWindow", u"...", None))
        self.ctrl_tab_widget.setTabText(self.ctrl_tab_widget.indexOf(self.gcode_load), QCoreApplication.translate("MainWindow", u"GCode", None))
        self.zero_xy_pb.setText(QCoreApplication.translate("MainWindow", u"XY = 0", None))
        self.zero_y_pb.setText(QCoreApplication.translate("MainWindow", u"Y = 0", None))
        self.z_axis_l.setText(QCoreApplication.translate("MainWindow", u"Z", None))
        self.wpos_y_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.wpos_l.setText(QCoreApplication.translate("MainWindow", u"WPos", None))
        self.zero_z_pb.setText(QCoreApplication.translate("MainWindow", u"Z = 0", None))
        self.mpos_y_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.mpos_z_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.x_axis_l.setText(QCoreApplication.translate("MainWindow", u"X", None))
        self.wpos_x_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.axis_l.setText(QCoreApplication.translate("MainWindow", u"Axis:", None))
        self.mpos_l.setText(QCoreApplication.translate("MainWindow", u"MPos", None))
        self.wpos_z_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.zero_x_pb.setText(QCoreApplication.translate("MainWindow", u"X = 0", None))
        self.y_axis_l.setText(QCoreApplication.translate("MainWindow", u"Y", None))
        self.mpos_x_l.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.z_plus_pb.setText(QCoreApplication.translate("MainWindow", u"Z+", None))
        self.z_minus_pb.setText(QCoreApplication.translate("MainWindow", u"Z-", None))
        self.x_minus_y_plus_pb.setText(QCoreApplication.translate("MainWindow", u"X- Y+", None))
        self.x_plus_y_minus_pb.setText(QCoreApplication.translate("MainWindow", u"X+ Y-", None))
        self.x_minus_pb.setText(QCoreApplication.translate("MainWindow", u"X-", None))
        self.x_minus_y_minus_pb.setText(QCoreApplication.translate("MainWindow", u"X- Y-", None))
        self.y_plus_pb.setText(QCoreApplication.translate("MainWindow", u"Y+", None))
        self.center_tb.setText(QCoreApplication.translate("MainWindow", u"Center", None))
        self.y_minus_pb.setText(QCoreApplication.translate("MainWindow", u"Y-", None))
        self.x_plus_y_plus_pb.setText(QCoreApplication.translate("MainWindow", u"X+ Y+", None))
        self.x_plus_pb.setText(QCoreApplication.translate("MainWindow", u"X+", None))
        self.z_jog_l_2.setText(QCoreApplication.translate("MainWindow", u"Z step [mm]", None))
        self.z_step_cb.setItemText(0, QCoreApplication.translate("MainWindow", u"100.0", None))
        self.z_step_cb.setItemText(1, QCoreApplication.translate("MainWindow", u"10.0", None))
        self.z_step_cb.setItemText(2, QCoreApplication.translate("MainWindow", u"5.0", None))
        self.z_step_cb.setItemText(3, QCoreApplication.translate("MainWindow", u"1.0", None))
        self.z_step_cb.setItemText(4, QCoreApplication.translate("MainWindow", u"0.5", None))
        self.z_step_cb.setItemText(5, QCoreApplication.translate("MainWindow", u"0.1", None))
        self.z_step_cb.setItemText(6, QCoreApplication.translate("MainWindow", u"0.05", None))
        self.z_step_cb.setItemText(7, QCoreApplication.translate("MainWindow", u"0.01", None))

        self.z_mul_10_pb.setText(QCoreApplication.translate("MainWindow", u"x10", None))
        self.z_div_10_pb.setText(QCoreApplication.translate("MainWindow", u"/10", None))
        self.z_minus_1_pb.setText(QCoreApplication.translate("MainWindow", u"-1.0", None))
        self.z_plus_1_pb.setText(QCoreApplication.translate("MainWindow", u"+1.0", None))
        self.xy_jog_l.setText(QCoreApplication.translate("MainWindow", u"XY step [mm]", None))
        self.xy_step_cb.setItemText(0, QCoreApplication.translate("MainWindow", u"100.0", None))
        self.xy_step_cb.setItemText(1, QCoreApplication.translate("MainWindow", u"10.0", None))
        self.xy_step_cb.setItemText(2, QCoreApplication.translate("MainWindow", u"5.0", None))
        self.xy_step_cb.setItemText(3, QCoreApplication.translate("MainWindow", u"1.0", None))
        self.xy_step_cb.setItemText(4, QCoreApplication.translate("MainWindow", u"0.5", None))
        self.xy_step_cb.setItemText(5, QCoreApplication.translate("MainWindow", u"0.1", None))
        self.xy_step_cb.setItemText(6, QCoreApplication.translate("MainWindow", u"0.05", None))
        self.xy_step_cb.setItemText(7, QCoreApplication.translate("MainWindow", u"0.01", None))

        self.xy_plus_1_pb.setText(QCoreApplication.translate("MainWindow", u"+1.0", None))
        self.xy_div_10_pb.setText(QCoreApplication.translate("MainWindow", u"/10", None))
        self.xy_mul_10_pb.setText(QCoreApplication.translate("MainWindow", u"x10", None))
        self.xy_minus_1_pb.setText(QCoreApplication.translate("MainWindow", u"-1.0", None))
        self.feed_ov_title_l.setText(QCoreApplication.translate("MainWindow", u"Feed", None))
#if QT_CONFIG(tooltip)
        self.feed_ov_sl.setToolTip(QCoreApplication.translate("MainWindow", u"Feed override, from 10% to 200%", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.feed_ov_sb.setToolTip(QCoreApplication.translate("MainWindow", u"Feed override, from 10% to 200%", None))
#endif // QT_CONFIG(tooltip)
        self.feed_ov_sb.setSuffix(QCoreApplication.translate("MainWindow", u"%", None))
#if QT_CONFIG(tooltip)
        self.cur_feed_l.setToolTip(QCoreApplication.translate("MainWindow", u"Current feed rate", None))
#endif // QT_CONFIG(tooltip)
        self.cur_feed_l.setText(QCoreApplication.translate("MainWindow", u"-", None))
        self.spindle_ov_title_l.setText(QCoreApplication.translate("MainWindow", u"Spindle", None))
#if QT_CONFIG(tooltip)
        self.spindle_ov_sl.setToolTip(QCoreApplication.translate("MainWindow", u"Spindle override, from 10% to 200%", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.spindle_ov_sb.setToolTip(QCoreApplication.translate("MainWindow", u"Spindle override, from 10% to 200%", None))
#endif // QT_CONFIG(tooltip)
        self.spindle_ov_sb.setSuffix(QCoreApplication.translate("MainWindow", u"%", None))
#if QT_CONFIG(tooltip)
        self.cur_spindle_l.setToolTip(QCoreApplication.translate("MainWindow", u"Current spindle speed", None))
#endif // QT_CONFIG(tooltip)
        self.cur_spindle_l.setText(QCoreApplication.translate("MainWindow", u"-", None))
        self.rapid_ov_title_l.setText(QCoreApplication.translate("MainWindow", u"Rapid", None))
#if QT_CONFIG(tooltip)
        self.rapid_ov_sl.setToolTip(QCoreApplication.translate("MainWindow", u"Rapid override: 25%, 50% or 100%", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.rapid_ov_l.setToolTip(QCoreApplication.translate("MainWindow", u"Rapid override", None))
#endif // QT_CONFIG(tooltip)
        self.rapid_ov_l.setText(QCoreApplication.translate("MainWindow", u"100%", None))
        self.jog_probe_tab_widget.setTabText(self.jog_probe_tab_widget.indexOf(self.jog_tab), QCoreApplication.translate("MainWindow", u"Jog", None))
        self.probe_pb.setText(QCoreApplication.translate("MainWindow", u"PROBE", None))
#if QT_CONFIG(tooltip)
        self.get_bbox_pb.setToolTip(QCoreApplication.translate("MainWindow", u"Use the G-code bounding box", None))
#endif // QT_CONFIG(tooltip)
        self.get_bbox_pb.setText(QCoreApplication.translate("MainWindow", u"GET BBOX", None))
#if QT_CONFIG(tooltip)
        self.ABL_pb.setToolTip(QCoreApplication.translate("MainWindow", u"Probe for bed levelling", None))
#endif // QT_CONFIG(tooltip)
        self.ABL_pb.setText(QCoreApplication.translate("MainWindow", u"ABL", None))
#if QT_CONFIG(tooltip)
        self.abl_active_chb.setToolTip(QCoreApplication.translate("MainWindow", u"Apply ABL if checked", None))
#endif // QT_CONFIG(tooltip)
        self.abl_active_chb.setText("")
        self.min_l.setText(QCoreApplication.translate("MainWindow", u"Min", None))
        self.max_l.setText(QCoreApplication.translate("MainWindow", u"Max", None))
        self.step_l.setText(QCoreApplication.translate("MainWindow", u"Step", None))
        self.n_step_l.setText(QCoreApplication.translate("MainWindow", u"N", None))
        self.x_l.setText(QCoreApplication.translate("MainWindow", u"X", None))
        self.y_l.setText(QCoreApplication.translate("MainWindow", u"Y", None))
        self.z_l.setText(QCoreApplication.translate("MainWindow", u"Z", None))
        self.send_pb.setText(QCoreApplication.translate("MainWindow", u"Send", None))
        self.clear_terminal_pb.setText(QCoreApplication.translate("MainWindow", u"Clear", None))
        self.jog_probe_tab_widget.setTabText(self.jog_probe_tab_widget.indexOf(self.probe_terminal_tab), QCoreApplication.translate("MainWindow", u"Probe/Terminal", None))
        self.ctrl_tab_widget.setTabText(self.ctrl_tab_widget.indexOf(self.sender_tab), QCoreApplication.translate("MainWindow", u"Sender", None))
#if QT_CONFIG(tooltip)
        self.probe_led_la.setToolTip(QCoreApplication.translate("MainWindow", u"Probe in idle", None))
#endif // QT_CONFIG(tooltip)
        self.probe_led_la.setText("")
#if QT_CONFIG(tooltip)
        self.abl_led_la.setToolTip(QCoreApplication.translate("MainWindow", u"ABL not applied", None))
#endif // QT_CONFIG(tooltip)
        self.abl_led_la.setText("")
#if QT_CONFIG(tooltip)
        self.apply_alignment_tb_2.setToolTip(QCoreApplication.translate("MainWindow", u"Apply alignment", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.apply_alignment_tb_2.setStatusTip(QCoreApplication.translate("MainWindow", u"Alignment OFF", None))
#endif // QT_CONFIG(statustip)
        self.apply_alignment_tb_2.setText(QCoreApplication.translate("MainWindow", u"...", None))
#if QT_CONFIG(tooltip)
        self.soft_reset_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Soft reset: stops the machine", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.soft_reset_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Send a soft reset command to the machine.", None))
#endif // QT_CONFIG(statustip)
        self.soft_reset_tb.setText(QCoreApplication.translate("MainWindow", u"SOFT RESET", None))
        self.status_l.setText(QCoreApplication.translate("MainWindow", u"Not Connected", None))
        self.connection_box.setTitle("")
#if QT_CONFIG(tooltip)
        self.serial_ports_cb.setToolTip(QCoreApplication.translate("MainWindow", u"Available serial ports.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.serial_ports_cb.setStatusTip(QCoreApplication.translate("MainWindow", u"Serial port of the machine", None))
#endif // QT_CONFIG(statustip)
#if QT_CONFIG(tooltip)
        self.serial_baud_cb.setToolTip(QCoreApplication.translate("MainWindow", u"Serial port baudrate [bps]", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.serial_baud_cb.setStatusTip(QCoreApplication.translate("MainWindow", u"Serial port baud rate [bps]", None))
#endif // QT_CONFIG(statustip)
        self.serial_baud_cb.setCurrentText("")
#if QT_CONFIG(statustip)
        self.refresh_pb.setStatusTip(QCoreApplication.translate("MainWindow", u"Refresh serial port list.", None))
#endif // QT_CONFIG(statustip)
        self.refresh_pb.setText(QCoreApplication.translate("MainWindow", u"Refresh", None))
#if QT_CONFIG(statustip)
        self.connect_pb.setStatusTip(QCoreApplication.translate("MainWindow", u"Connect to selected serial port.", None))
#endif // QT_CONFIG(statustip)
        self.connect_pb.setText(QCoreApplication.translate("MainWindow", u"Connect", None))
#if QT_CONFIG(tooltip)
        self.unlock_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Unlock ($X)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.unlock_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Send the unlock command to the machine.", None))
#endif // QT_CONFIG(statustip)
        self.unlock_tb.setText(QCoreApplication.translate("MainWindow", u"UNLOCK", None))
#if QT_CONFIG(tooltip)
        self.homing_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Home ($H)", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.homing_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Execute homing procedure.", None))
#endif // QT_CONFIG(statustip)
        self.homing_tb.setText(QCoreApplication.translate("MainWindow", u"HOME", None))
#if QT_CONFIG(tooltip)
        self.play_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Start the job", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.play_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Send the selected gcode file.", None))
#endif // QT_CONFIG(statustip)
        self.play_tb.setText(QCoreApplication.translate("MainWindow", u"PLAY", None))
#if QT_CONFIG(tooltip)
        self.pause_resume_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Pause / resume", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.pause_resume_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Pause/Hold the machine.", None))
#endif // QT_CONFIG(statustip)
        self.pause_resume_tb.setText(QCoreApplication.translate("MainWindow", u"PAUSE/RESUME", None))
#if QT_CONFIG(tooltip)
        self.stop_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Stop the job", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.stop_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Stop sending the gcode file.", None))
#endif // QT_CONFIG(statustip)
        self.stop_tb.setText(QCoreApplication.translate("MainWindow", u"STOP", None))
#if QT_CONFIG(tooltip)
        self.tool_change_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Tool change", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.tool_change_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Execute a tool change procedure.", None))
#endif // QT_CONFIG(statustip)
        self.tool_change_tb.setText(QCoreApplication.translate("MainWindow", u"TOOL CHANGE", None))
        self.main_tab_widget.setTabText(self.main_tab_widget.indexOf(self.control_tab), QCoreApplication.translate("MainWindow", u"CONTROL", None))
        self.camera_la.setText("")
        self.tool_or_camera_tb.setText(QCoreApplication.translate("MainWindow", u"TOOL POSITION", None))
        self.label_16.setText(QCoreApplication.translate("MainWindow", u"Camera Selection", None))
        self.camera_zoom_la.setText(QCoreApplication.translate("MainWindow", u"Zoom", None))
        self.camera_list_pb.setText(QCoreApplication.translate("MainWindow", u"...", None))
        self.z_plus_pb_2.setText(QCoreApplication.translate("MainWindow", u"Z+", None))
        self.z_minus_pb_2.setText(QCoreApplication.translate("MainWindow", u"Z-", None))
        self.x_minus_y_plus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X- Y+", None))
        self.x_plus_y_minus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X+ Y-", None))
        self.x_minus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X-", None))
        self.x_minus_y_minus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X- Y-", None))
        self.y_plus_pb_2.setText(QCoreApplication.translate("MainWindow", u"Y+", None))
        self.center_tb_2.setText(QCoreApplication.translate("MainWindow", u"Center", None))
        self.y_minus_pb_2.setText(QCoreApplication.translate("MainWindow", u"Y-", None))
        self.x_plus_y_plus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X+ Y+", None))
        self.x_plus_pb_2.setText(QCoreApplication.translate("MainWindow", u"X+", None))
        self.z_jog_l_4.setText(QCoreApplication.translate("MainWindow", u"Z step [mm]", None))
        self.z_step_cb_2.setItemText(0, QCoreApplication.translate("MainWindow", u"100.0", None))
        self.z_step_cb_2.setItemText(1, QCoreApplication.translate("MainWindow", u"10.0", None))
        self.z_step_cb_2.setItemText(2, QCoreApplication.translate("MainWindow", u"5.0", None))
        self.z_step_cb_2.setItemText(3, QCoreApplication.translate("MainWindow", u"1.0", None))
        self.z_step_cb_2.setItemText(4, QCoreApplication.translate("MainWindow", u"0.5", None))
        self.z_step_cb_2.setItemText(5, QCoreApplication.translate("MainWindow", u"0.1", None))
        self.z_step_cb_2.setItemText(6, QCoreApplication.translate("MainWindow", u"0.05", None))
        self.z_step_cb_2.setItemText(7, QCoreApplication.translate("MainWindow", u"0.01", None))

        self.z_mul_10_pb_2.setText(QCoreApplication.translate("MainWindow", u"x10", None))
        self.z_div_10_pb_2.setText(QCoreApplication.translate("MainWindow", u"/10", None))
        self.z_minus_1_pb_2.setText(QCoreApplication.translate("MainWindow", u"-1.0", None))
        self.z_plus_1_pb_2.setText(QCoreApplication.translate("MainWindow", u"+1.0", None))
        self.xy_jog_l_2.setText(QCoreApplication.translate("MainWindow", u"XY step [mm]", None))
        self.xy_step_cb_2.setItemText(0, QCoreApplication.translate("MainWindow", u"100.0", None))
        self.xy_step_cb_2.setItemText(1, QCoreApplication.translate("MainWindow", u"10.0", None))
        self.xy_step_cb_2.setItemText(2, QCoreApplication.translate("MainWindow", u"5.0", None))
        self.xy_step_cb_2.setItemText(3, QCoreApplication.translate("MainWindow", u"1.0", None))
        self.xy_step_cb_2.setItemText(4, QCoreApplication.translate("MainWindow", u"0.5", None))
        self.xy_step_cb_2.setItemText(5, QCoreApplication.translate("MainWindow", u"0.1", None))
        self.xy_step_cb_2.setItemText(6, QCoreApplication.translate("MainWindow", u"0.05", None))
        self.xy_step_cb_2.setItemText(7, QCoreApplication.translate("MainWindow", u"0.01", None))

        self.xy_plus_1_pb_2.setText(QCoreApplication.translate("MainWindow", u"+1.0", None))
        self.xy_div_10_pb_2.setText(QCoreApplication.translate("MainWindow", u"/10", None))
        self.xy_mul_10_pb_2.setText(QCoreApplication.translate("MainWindow", u"x10", None))
        self.xy_minus_1_pb_2.setText(QCoreApplication.translate("MainWindow", u"-1.0", None))
        self.z_axis_l_2.setText(QCoreApplication.translate("MainWindow", u"Z", None))
        self.mpos_y_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.x_axis_l_2.setText(QCoreApplication.translate("MainWindow", u"X", None))
        self.mpos_z_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.mpos_x_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.wpos_l_2.setText(QCoreApplication.translate("MainWindow", u"WPos", None))
        self.wpos_x_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.mpos_l_2.setText(QCoreApplication.translate("MainWindow", u"MPos", None))
        self.wpos_z_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.axis_l_2.setText(QCoreApplication.translate("MainWindow", u"Axis:", None))
        self.y_axis_l_2.setText(QCoreApplication.translate("MainWindow", u"Y", None))
        self.wpos_y_l_2.setText(QCoreApplication.translate("MainWindow", u"0.0", None))
        self.flip_horizontally_tb.setText(QCoreApplication.translate("MainWindow", u"FLIP HOR", None))
        self.flip_vertically_tb.setText(QCoreApplication.translate("MainWindow", u"FLIP VER", None))
#if QT_CONFIG(tooltip)
        self.load_align_layer_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Load drill file", None))
#endif // QT_CONFIG(tooltip)
        self.load_align_layer_tb.setText(QCoreApplication.translate("MainWindow", u"...", None))
#if QT_CONFIG(tooltip)
        self.add_point_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Add alignment point", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.add_point_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Add alignment point", None))
#endif // QT_CONFIG(statustip)
        self.add_point_tb.setText(QCoreApplication.translate("MainWindow", u"+", None))
#if QT_CONFIG(tooltip)
        self.remove_point_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Remove selected points", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.remove_point_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Remove alignment point", None))
#endif // QT_CONFIG(statustip)
        self.remove_point_tb.setText(QCoreApplication.translate("MainWindow", u"-", None))
#if QT_CONFIG(shortcut)
        self.remove_point_tb.setShortcut(QCoreApplication.translate("MainWindow", u"Ctrl+G", None))
#endif // QT_CONFIG(shortcut)
#if QT_CONFIG(tooltip)
        self.apply_alignment_tb.setToolTip(QCoreApplication.translate("MainWindow", u"Apply alignment", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(statustip)
        self.apply_alignment_tb.setStatusTip(QCoreApplication.translate("MainWindow", u"Alignment OFF", None))
#endif // QT_CONFIG(statustip)
        self.apply_alignment_tb.setText(QCoreApplication.translate("MainWindow", u"...", None))
        self.label_17.setText(QCoreApplication.translate("MainWindow", u"Error/STD_Deviation", None))
        self.label_18.setText(QCoreApplication.translate("MainWindow", u"No value available", None))
        self.main_tab_widget.setTabText(self.main_tab_widget.indexOf(self.align_tab), QCoreApplication.translate("MainWindow", u"ALIGN", None))
        self.allignment_drill_diameter_la_2.setText(QCoreApplication.translate("MainWindow", u"Serial Error Warning Threshold", None))
        self.allignment_drill_diameter_la_3.setText(QCoreApplication.translate("MainWindow", u"Serial Error Critical Threshold", None))
        self.grbl_simulator_la.setText(QCoreApplication.translate("MainWindow", u"GRBL Simulator", None))
#if QT_CONFIG(tooltip)
        self.grbl_simulator_chb.setToolTip(QCoreApplication.translate("MainWindow", u"Adds a simulated GRBL 1.1 controller at the end of the serial port list, to try the sender without a machine.", None))
#endif // QT_CONFIG(tooltip)
        self.grbl_simulator_chb.setText(QCoreApplication.translate("MainWindow", u"List in the serial ports", None))
        self.grbl_simulator_speed_la.setText(QCoreApplication.translate("MainWindow", u"GRBL Simulator Speed", None))
#if QT_CONFIG(tooltip)
        self.grbl_simulator_speed_dsb.setToolTip(QCoreApplication.translate("MainWindow", u"How many times faster than real time the simulated machine moves.", None))
#endif // QT_CONFIG(tooltip)
        self.grbl_simulator_speed_dsb.setSuffix(QCoreApplication.translate("MainWindow", u" x", None))
        self.confirm_play_la.setText(QCoreApplication.translate("MainWindow", u"Confirm Play", None))
        self.confirm_homing_la.setText(QCoreApplication.translate("MainWindow", u"Confirm Homing", None))
        self.confirm_tool_change_la.setText(QCoreApplication.translate("MainWindow", u"Confirm Tool Change", None))
        self.confirm_zero_la.setText(QCoreApplication.translate("MainWindow", u"Confirm Work Zero", None))
        self.layer_colors_section_la.setText(QCoreApplication.translate("MainWindow", u"LAYER COLORS", None))
        self.top_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"TOP LAYER COLOR", None))
        self.bottom_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"BOTTOM LAYER COLOR", None))
        self.bottom_layer_color_la.setText("")
        self.drill_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"DRILL LAYER COLOR", None))
        self.nc_top_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"NC TOP LAYER COLOR", None))
        self.top_layer_color_la.setText("")
        self.profile_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"PROFILE LAYER COLOR", None))
        self.nc_bottom_layer_color_pb.setText(QCoreApplication.translate("MainWindow", u"NC BOTTOM LAYER COLOR", None))
        self.profile_layer_color_la.setText("")
        self.drill_layer_color_la.setText("")
        self.nc_top_layer_color_la.setText("")
        self.nc_bottom_layer_color_la.setText("")
        self.layer_colors_section_la_2.setText(QCoreApplication.translate("MainWindow", u"SERIAL SETTINGS", None))
        self.settings_sub_tab.setTabText(self.settings_sub_tab.indexOf(self.application_settings_tab), QCoreApplication.translate("MainWindow", u"Application Settings", None))
        self.x_axis_la.setText(QCoreApplication.translate("MainWindow", u"X (top-down mirror)", None))
        self.x_la_2.setText(QCoreApplication.translate("MainWindow", u"Y (left-right mirror)", None))
        self.mirroring_axis_la.setText(QCoreApplication.translate("MainWindow", u"Mirroring axis", None))
        self.x_mirror_rb.setText("")
        self.y_mirror_rb.setText("")
        self.probe_settings_section_la.setText(QCoreApplication.translate("MainWindow", u"PROBE SETTINGS", None))
        self.jobs_common_settings_section_la.setText(QCoreApplication.translate("MainWindow", u"JOBS COMMON SETTINGS", None))
        self.z_feedrate_la.setText(QCoreApplication.translate("MainWindow", u"Z FEEDRATE", None))
        self.xy_feedrate_la.setText(QCoreApplication.translate("MainWindow", u"XY FEEDRATE", None))
        self.probe_feedrate_la.setText(QCoreApplication.translate("MainWindow", u"PROBE FEEDRATE", None))
        self.hold_on_probe_chb.setText(QCoreApplication.translate("MainWindow", u"Hold On Probe", None))
        self.zeroing_after_probe_chb.setText(QCoreApplication.translate("MainWindow", u"Z=0 After Probe", None))
        self.feedrates_section_la.setText(QCoreApplication.translate("MainWindow", u"FEEDRATES [mm/min]", None))
        self.tool_change_procedure_section_la.setText(QCoreApplication.translate("MainWindow", u"TOOL CHANGE PROCEDURE", None))
        self.x_la.setText(QCoreApplication.translate("MainWindow", u"X", None))
        self.y_la.setText(QCoreApplication.translate("MainWindow", u"Y", None))
        self.z_la.setText(QCoreApplication.translate("MainWindow", u"Z", None))
        self.tool_probe_mpos_la.setText(QCoreApplication.translate("MainWindow", u"Tool Probe MPos", None))
        self.tool_probe_wm_pos_chb.setText(QCoreApplication.translate("MainWindow", u"Working Position", None))
        self.tool_probe_wpos_la.setText(QCoreApplication.translate("MainWindow", u"Tool Probe WPos", None))
        self.get_tool_probe_pb.setText(QCoreApplication.translate("MainWindow", u"Get Tool Probe Position", None))
        self.tool_probe_z_limit_la.setText(QCoreApplication.translate("MainWindow", u"Tool Probe Z Limit", None))
        self.tool_change_la.setText(QCoreApplication.translate("MainWindow", u"Tool Change MPos", None))
        self.get_tool_change_pb.setText(QCoreApplication.translate("MainWindow", u"Get Tool Change Position", None))
        self.tool_change_mode_la.setText(QCoreApplication.translate("MainWindow", u"Tool Change Mode", None))
        self.tool_setter_la.setText(QCoreApplication.translate("MainWindow", u"Tool Setter", None))
        self.tool_setter_wpos_chb.setText(QCoreApplication.translate("MainWindow", u"Working Position", None))
        self.safe_z_la.setText(QCoreApplication.translate("MainWindow", u"Safe Z MPos", None))
        self.tool_probe_backoff_la.setText(QCoreApplication.translate("MainWindow", u"Probe Backoff", None))
        self.spindle_stop_dwell_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Stop Dwell [s]", None))
#if QT_CONFIG(tooltip)
        self.spindle_restart_delay_la.setToolTip(QCoreApplication.translate("MainWindow", u"Time given to the spindle to get back to speed when a job is resumed after a rejected line, before the motion restarts.", None))
#endif // QT_CONFIG(tooltip)
        self.spindle_restart_delay_la.setText(QCoreApplication.translate("MainWindow", u"Spindle Restart Delay [s]", None))
#if QT_CONFIG(tooltip)
        self.spindle_restart_delay_dsb.setToolTip(QCoreApplication.translate("MainWindow", u"Time given to the spindle to get back to speed when a job is resumed after a rejected line, before the motion restarts.", None))
#endif // QT_CONFIG(tooltip)
#if QT_CONFIG(tooltip)
        self.tool_change_homing_warning_la.setToolTip(QCoreApplication.translate("MainWindow", u"Ask for a confirmation before a tool change when the machine has not been homed since the connection: the tool change moves to absolute machine positions. Off by default; turn it on for a machine with homing switches.", None))
#endif // QT_CONFIG(tooltip)
        self.tool_change_homing_warning_la.setText(QCoreApplication.translate("MainWindow", u"Warn If Not Homed", None))
#if QT_CONFIG(tooltip)
        self.tool_change_homing_warning_chb.setToolTip(QCoreApplication.translate("MainWindow", u"Ask for a confirmation before a tool change when the machine has not been homed since the connection: the tool change moves to absolute machine positions. Off by default; turn it on for a machine with homing switches.", None))
#endif // QT_CONFIG(tooltip)
        self.settings_sub_tab.setTabText(self.settings_sub_tab.indexOf(self.jobs_machine_settings_tab), QCoreApplication.translate("MainWindow", u"Jobs/Machine Settings", None))
        self.alignment_drill_section_la.setText(QCoreApplication.translate("MainWindow", u"ALIGNMENT DRILL SETTINGS", None))
        self.allignment_drill_diameter_la.setText(QCoreApplication.translate("MainWindow", u"Alignment Drill diameter [mm]", None))
        self.alignment_camera_tool_offset_section_la.setText(QCoreApplication.translate("MainWindow", u"CAMERA/TOOL SETTINGS", None))
        self.get_tool_camera_offset_pb.setText(QCoreApplication.translate("MainWindow", u"Get Tool Camera Offset", None))
        self.tool_camera_offset_la.setText(QCoreApplication.translate("MainWindow", u"Tool-Camera Offset", None))
        self.flip_cam_v_chb.setText("")
        self.flip_cam_h_la.setText(QCoreApplication.translate("MainWindow", u"Flip Camera Horizontally", None))
        self.flip_cam_v_la.setText(QCoreApplication.translate("MainWindow", u"Flip Camera Vertically", None))
        self.rotate_cam_la.setText(QCoreApplication.translate("MainWindow", u"Rotate Camera", None))
        self.settings_sub_tab.setTabText(self.settings_sub_tab.indexOf(self.alignment_settings_tab), QCoreApplication.translate("MainWindow", u"Alignment Settings", None))
        self.restore_settings_preferences_pb.setText(QCoreApplication.translate("MainWindow", u"Restore Settings/Preferences", None))
        self.save_settings_preferences_pb.setText(QCoreApplication.translate("MainWindow", u"Save Settings/Preferences", None))
        self.main_tab_widget.setTabText(self.main_tab_widget.indexOf(self.settings_tab), QCoreApplication.translate("MainWindow", u"Settings/Preferences", None))
        self.menuFile.setTitle(QCoreApplication.translate("MainWindow", u"File", None))
        self.menuConsole.setTitle(QCoreApplication.translate("MainWindow", u"Console", None))
        self.menu_set_level.setTitle(QCoreApplication.translate("MainWindow", u"Set Level", None))
        self.menuAbout.setTitle(QCoreApplication.translate("MainWindow", u"Help", None))
        self.menuStyle.setTitle(QCoreApplication.translate("MainWindow", u"Style", None))
    # retranslateUi

