sap.ui.define([
	"sap/ui/core/mvc/Controller",
	"com/jype/fi/zjypefi0010/model/models",
	"sap/ui/model/Filter",
	"sap/ui/model/FilterOperator",
	"sap/m/MessageBox"
], function (Controller, Model, Filter, FilterOperator, MessageBox) {
	"use strict";
	return Controller.extend("com.jype.fi.zjypefi0010.controller.Main", {
		entitySetF4L: "/ZDD_VH_LEDGER_01",


		/******************************************************************
		 * UI5 Life Cycle
		 ******************************************************************/
		onInit: function () {
			this.getView().setModel(Model.createAddSearchModel(), "AddSelect");
			this.i18n = this.getOwnerComponent().getModel("i18n").getResourceBundle();
		},

		/******************************************************************
		 * Private Function
		 ******************************************************************/
		_setDefaultLedgerInUI: function (that) {
			let oSmartFilterBar = that.getView().byId("SFB_Main");

			let oDetermineFilterLedger = oSmartFilterBar.determineFilterItemByName("Ledger");
			oDetermineFilterLedger.getControl().setBusy(true);

			var p = this._readLeadingLedgerFromBackend(that);
			p.done(function (sResult) {
				if (oSmartFilterBar.getFilterData() && !oSmartFilterBar.getFilterData().Ledger) {
					oSmartFilterBar.setFilterData({
						"Ledger": sResult
					}, false);
					oDetermineFilterLedger.getControl().setBusy(false);
				}
			}.bind(this));
		},

		_readLeadingLedgerFromBackend: function (that) {
			let oDefer = jQuery.Deferred();
			let thiss = that;
			let oSetting = {
				"$orderby": "IsLeadingLedger desc"
			};
			this.getView().getModel().read(this.entitySetF4L, {
				urlParameters: oSetting,
				success: function (oResult) {
					for (let i = 0; i < oResult.results.length; i++) {
						let bLedger = oResult.results[i].IsLeadingLedger;
						if (bLedger === "X" || bLedger === true) {
							thiss.sLeadingLedger = oResult.results[i].Ledger;
							break;
						}
					}
					oDefer.resolve(thiss.sLeadingLedger);
				},
				error: function (oError) {
					jQuery.sap.log.error("Leading Ledger could not be determined via oData");
					if (oError && oError.response) {
						jQuery.sap.log.info(oError.response.statusText);
					}
					if (oError) {
						jQuery.sap.log.info(oError.message);
					}
					oDefer.reject(oError);
					if (thiss.oPlaceholderContainer) {
						thiss.oPlaceholderContainer.hidePlaceholder();
						thiss.getView().byId("SFB_Main").resumeSelection();
					}
				}
			});
			return oDefer.promise();
		},

		_setDefaultOperationOfDateRangeType: function (oEvent) {
			if (oEvent.getFiscalYearVariant() !== "") {
				oEvent.setOperation("FISCAL_YEAR_TO_DATE");
			} else {
				oEvent.setOperation("YEARTODATE");
			}
			oEvent.getModel().checkUpdate(true);
		},

		_initializeOperationOfDateRangeType: function (oEvent) {
			oEvent.setOperation("YEARTODATE");
			oEvent.setOperation("DATERANGE");
			oEvent.getModel().checkUpdate(true);
			if (oEvent.validate) {
				oEvent.validate();
			}
		},

		_convToFilterDateNew: function (input) {
			if (input !== null && input !== undefined) {
				var sMonth = input.getMonth() + 1;
				if (sMonth < 10) {
					sMonth = "0" + sMonth;
				}
				var date = input.getDate();
				if (date < 10) {
					date = "0" + date;
				}
				return input.getFullYear() + "-" + sMonth + "-" + date + "T00:00:00Z";
			} else {
				return "";
			}
		},

		/******************************************************************
		 * Event Handler
		 ******************************************************************/

		onInitFilterBar: function (E) {
			let oSmartFilterBar = this.getView().byId("SFB_Main");
			let oDetermineFilter = oSmartFilterBar.determineFilterItemByName("PostingDate");
			if (oDetermineFilter) {
				oDetermineFilter.setVisible(true);
				oDetermineFilter.setVisibleInFilterBar(true);

				var oConditionPostingDate = oSmartFilterBar.getConditionTypeByKey("PostingDate");
				this._setDefaultOperationOfDateRangeType(oConditionPostingDate);
			}
			oDetermineFilter = oSmartFilterBar.determineFilterItemByName("ClearingDate");
			if (oDetermineFilter) {
				oDetermineFilter.setVisible(true);
				oDetermineFilter.setVisibleInFilterBar(false);
			}
			let oDermineFilterCT = oSmartFilterBar.determineFilterItemByName("CreationDateTime");
			if (oDermineFilterCT && oDermineFilterCT.getControl() && oDermineFilterCT.getControl().addOption) {
				oDermineFilterCT.getControl().addOption("TODATETIME");
				oDermineFilterCT.getControl().addOption("FROMDATETIME");
			}
			let oDermineFilterLCT = oSmartFilterBar.determineFilterItemByName("LastChangeDateTime");
			if (oDermineFilterLCT && oDermineFilterLCT.getControl() && oDermineFilterLCT.getControl().addOption) {
				oDermineFilterLCT.getControl().addOption("TODATETIME");
				oDermineFilterLCT.getControl().addOption("FROMDATETIME");
			}

			let oDetermineFilterLedger = oSmartFilterBar.determineFilterItemByName("Ledger");
			let oLedgerInput = oDetermineFilterLedger.getControl();
			oLedgerInput.setBusyIndicatorDelay(0);


			this._setDefaultLedgerInUI(this);
			this.bIsFilterBarInitialized = true;
		},

		onChangeStatus: function (oEvent, param) {
			let oSmartFilterBar = this.getView().byId("SFB_Main");
			let oDetermineFilter = oSmartFilterBar.determineFilterItemByName("PostingDate");
			var oConditionPostingDate = oSmartFilterBar.getConditionTypeByKey("PostingDate");
			var oConditionClearingDate = oSmartFilterBar.getConditionTypeByKey("ClearingDate");
			let oSelect = (oEvent && oEvent.getSource) ? oEvent.getSource() : this.getView().byId("S_Status");
			switch (oSelect.getSelectedKey()) {
				case "DDLB_STATUS_ALL":
					this.getView().byId("CC_KeyDate").setVisible(false);
					if (oDetermineFilter) {
						oDetermineFilter.setVisible(true);
						oDetermineFilter.setVisibleInFilterBar(true);
					}
					if (!param) {
						oDetermineFilter = oSmartFilterBar.determineFilterItemByName("ClearingDate");
						if (oDetermineFilter) {
							oDetermineFilter.setVisible(true);
							oDetermineFilter.setVisibleInFilterBar(false);
						}

						this._setDefaultOperationOfDateRangeType(oConditionPostingDate);
						this._initializeOperationOfDateRangeType(oConditionClearingDate);
					}
					break;
				case "DDLB_STATUS_OPEN":
					this.getView().byId("CC_KeyDate").setVisible(true);
					if (!param) {
						if (oDetermineFilter) {
							oDetermineFilter.setVisible(true);
							oDetermineFilter.setVisibleInFilterBar(false);
						}
						oDetermineFilter = oSmartFilterBar.determineFilterItemByName("ClearingDate");
						if (oDetermineFilter) {
							oDetermineFilter.setVisible(true);
							oDetermineFilter.setVisibleInFilterBar(false);
						}
						this._initializeOperationOfDateRangeType(oConditionPostingDate);
						this._initializeOperationOfDateRangeType(oConditionClearingDate);
						this.getView().byId("DP_KeyDate").setDateValue(new Date());
					}
					oDetermineFilter = oSmartFilterBar.determineFilterItemByName("KeyDate");
					if (oDetermineFilter) {
						oDetermineFilter.setVisibleInFilterBar(true);
					}
					break;
				case "DDLB_STATUS_CLEARED":
					this.getView().byId("CC_KeyDate").setVisible(true);
					if (!param) {
						if (oDetermineFilter) {
							oDetermineFilter.setVisible(true);
							oDetermineFilter.setVisibleInFilterBar(false);
						}
						this._initializeOperationOfDateRangeType(oConditionPostingDate);
						this._setDefaultOperationOfDateRangeType(oConditionClearingDate);
						this.getView().byId("DP_KeyDate").setValue("");
					}
					oDetermineFilter = oSmartFilterBar.determineFilterItemByName("ClearingDate");
					if (oDetermineFilter) {
						oDetermineFilter.setVisible(true);
						oDetermineFilter.setVisibleInFilterBar(true);
					}
					oDetermineFilter = oSmartFilterBar.determineFilterItemByName("KeyDate");
					if (oDetermineFilter) {
						oDetermineFilter.setVisibleInFilterBar(true);
					}
			}
		},

		onKeyDateChanged: function (oEvent) {
			let sNewValue = oEvent.getParameter("newValue");
			if (sNewValue !== '' && sNewValue !== null) {
				Model.setNormalState(this.getView().getModel("AddSelect"), "KeyDate");
			}
		},

		onBeforeRebindTable: function (oEvent) {
			let oAddSelectData = this.getView().getModel("AddSelect").getData();
			let aBasicFilters = oEvent.getParameter("bindingParams").filters;

			/*************************************************************************
			 * 필수필드 체크
			*************************************************************************/

			if (oAddSelectData.Data.Status === "DDLB_STATUS_OPEN") {
				if (oAddSelectData.Data.KeyDate === null || oAddSelectData.Data.KeyDate === '') {
					let sErrorMessage = this.i18n.getText("Error_001", [this.i18n.getText("KeyDate")]);
					Model.setErrorState(
						this.getView().getModel("AddSelect"),
						"KeyDate",
						sErrorMessage
					);
					MessageBox.error(sErrorMessage);
					throw (sErrorMessage);
				} else {
					Model.setNormalState(this.getView().getModel("AddSelect"), "KeyDate");
				}
			}

			/*************************************************************************
			 * Clearing Status Selection 셋팅
			 *************************************************************************/
			switch (oAddSelectData.Data.Status) {
				case "DDLB_STATUS_ALL":
					break;
				case "DDLB_STATUS_OPEN":
					aBasicFilters.push(new Filter({
						path: "PostingDate",
						operator: FilterOperator.LE,
						value1: oAddSelectData.Data.KeyDate
					})); 
					aBasicFilters.push(new Filter({
						filters: [
							new Filter({
								path: 'ClearingDate',
								operator: FilterOperator.GT,
								value1: oAddSelectData.Data.KeyDate
							}),
							new Filter({
								path: 'ClearingDate',
								operator: FilterOperator.EQ,
								value1: null
							})
						],
						and: false
					}));
					break;
				case "DDLB_STATUS_CLEARED":
					if (oAddSelectData.Data.keyDate === null || oAddSelectData.Data.keyDate === "") {
						aBasicFilters.push(new Filter({
							path: "PostingDate",
							operator: FilterOperator.LE,
							value1: oAddSelectData.Data.KeyDate
						}));
						aBasicFilters.push(new Filter({
							path: "ClearingDate",
							operator: FilterOperator.GT,
							value1: oAddSelectData.Data.KeyDate
						}));
					} else {
						aBasicFilters.push(new Filter({
							path: "ClearingDate",
							operator: FilterOperator.NE,
							value1: null
						}));
					}
			}
			//oTable.setTableBindingPath("/ZDD_C_JOURNALENTRYITEM(P_KeyDate=datetime'" + "2024-04-08T00:00:00" + "',P_ClearingStatusSelection='" + 1 + "')/Results");
			//oTable.rebindTable(true)
		}
	});
});