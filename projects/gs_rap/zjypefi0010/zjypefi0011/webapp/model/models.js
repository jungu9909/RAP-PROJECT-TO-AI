sap.ui.define([
    "sap/ui/model/json/JSONModel",
    "sap/ui/Device"
],
    /**
     * provide app-view type models (as in the first "V" in MVVC)
     * 
     * @param {typeof sap.ui.model.json.JSONModel} JSONModel
     * @param {typeof sap.ui.Device} Device
     * 
     * @returns {Function} createDeviceModel() for providing runtime info for the device the UI5 app is running on
     */
    function (JSONModel, Device) {
        "use strict";

        let oAddSearch = {
            Data: {
                Status: 'DDLB_STATUS_ALL',
                KeyDate: null
            },
            valueState: {
                Status: 'None',
                KeyDate: 'None'

            },
            valueStateText: {
                Status: '',
                KeyDate: ''
            }
        };

        return {
            createDeviceModel: function () {
                var oModel = new JSONModel(Device);
                oModel.setDefaultBindingMode("OneWay");
                return oModel;
            },

            createAddSearchModel: function () {
                var oModel = new JSONModel(oAddSearch);
                oModel.setDefaultBindingMode("TwoWay");
                return oModel;
            },

            setErrorState: function (model, data, text) {
                model.setProperty(`/valueState/${data}`, 'Error');
                model.setProperty(`/valueStateText/${data}`, text);
            },

            setNormalState: function (model, data) {
                model.setProperty(`/valueState/${data}`, 'None');
                model.setProperty(`/valueStateText/${data}`, '');
            }
        };
    });