// You can find instructions for this file here:
// http://www.treeview.net

// Decide if the names are links or just the icons
USETEXTLINKS = 1  //replace 0 with 1 for hyperlinks

// Decide if the tree is to start all open or just showing the root folders
STARTALLOPEN = 0 //replace 0 with 1 to show the whole tree

ICONPATH = 'Support/' //change if the gif's folder is a subfolder, for example: 'images/'


USEICONS = 1

{
foldersTree = gFld("Title", "title.htm")
foldersTree.iconSrc = ICONPATH + "Gif/globe.gif"
Diag_Node = insFld(foldersTree, gFld("Clinical UDM mart.DM1", "diagram.htm"))
Diag_Node.iconSrc = ICONPATH + "Gif/diagram.gif"
Diag_Node.iconSrcClosed = ICONPATH + "Gif/diagram.gif"
Model_Node = insFld(Diag_Node, gFld("Logical", "Content/Model_238c4d13551b4233af76a3f8a49892b7.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/logical.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/logical.gif"
{
Submodel_6969b968f37f4c3d9c17e0183628aa4e = insFld(Model_Node, gFld("Main Model", "Content/Submodel_6969b968f37f4c3d9c17e0183628aa4e.htm"))
Submodel_6969b968f37f4c3d9c17e0183628aa4e.iconSrc = ICONPATH + "Gif/logmain.gif"
Submodel_6969b968f37f4c3d9c17e0183628aa4e.iconSrcClosed = ICONPATH + "Gif/logmain.gif"
SubmodelImgNode = insDoc(Submodel_6969b968f37f4c3d9c17e0183628aa4e, gLnk("R", "Model Image", "Content/Submodel_6969b968f37f4c3d9c17e0183628aa4e_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_6969b968f37f4c3d9c17e0183628aa4e, gFld("Entities", "Content/Sub_6969b968f37f4c3d9c17e0183628aa4e_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_6969b968f37f4c3d9c17e0183628aa4e, gFld("Attributes", "Content/Sub_6969b968f37f4c3d9c17e0183628aa4e_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_6969b968f37f4c3d9c17e0183628aa4e, gFld("Keys", "Content/Sub_6969b968f37f4c3d9c17e0183628aa4e_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_6969b968f37f4c3d9c17e0183628aa4e, gFld("Relationships", "Content/Sub_6969b968f37f4c3d9c17e0183628aa4e_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_bb225c2dbcd440cc942e2f984722b03d = insFld(Model_Node, gFld("OUTCOME FINDING METRIC", "Content/Submodel_bb225c2dbcd440cc942e2f984722b03d.htm"))
Submodel_bb225c2dbcd440cc942e2f984722b03d.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_bb225c2dbcd440cc942e2f984722b03d.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_bb225c2dbcd440cc942e2f984722b03d, gLnk("R", "Model Image", "Content/Submodel_bb225c2dbcd440cc942e2f984722b03d_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_bb225c2dbcd440cc942e2f984722b03d, gFld("Entities", "Content/Sub_bb225c2dbcd440cc942e2f984722b03d_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_bb225c2dbcd440cc942e2f984722b03d, gFld("Attributes", "Content/Sub_bb225c2dbcd440cc942e2f984722b03d_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_bb225c2dbcd440cc942e2f984722b03d, gFld("Keys", "Content/Sub_bb225c2dbcd440cc942e2f984722b03d_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_bb225c2dbcd440cc942e2f984722b03d, gFld("Relationships", "Content/Sub_bb225c2dbcd440cc942e2f984722b03d_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_f24076e0ed14422ea161684b325589bf = insFld(Model_Node, gFld("SUBJECT SEGMENT METRIC", "Content/Submodel_f24076e0ed14422ea161684b325589bf.htm"))
Submodel_f24076e0ed14422ea161684b325589bf.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_f24076e0ed14422ea161684b325589bf.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_f24076e0ed14422ea161684b325589bf, gLnk("R", "Model Image", "Content/Submodel_f24076e0ed14422ea161684b325589bf_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_f24076e0ed14422ea161684b325589bf, gFld("Entities", "Content/Sub_f24076e0ed14422ea161684b325589bf_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_f24076e0ed14422ea161684b325589bf, gFld("Attributes", "Content/Sub_f24076e0ed14422ea161684b325589bf_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_f24076e0ed14422ea161684b325589bf, gFld("Keys", "Content/Sub_f24076e0ed14422ea161684b325589bf_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_f24076e0ed14422ea161684b325589bf, gFld("Relationships", "Content/Sub_f24076e0ed14422ea161684b325589bf_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_8fc77f17ba0843d2be2dfb143840348c = insFld(Model_Node, gFld("SUBJECT TEST CHANGE METRIC", "Content/Submodel_8fc77f17ba0843d2be2dfb143840348c.htm"))
Submodel_8fc77f17ba0843d2be2dfb143840348c.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_8fc77f17ba0843d2be2dfb143840348c.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_8fc77f17ba0843d2be2dfb143840348c, gLnk("R", "Model Image", "Content/Submodel_8fc77f17ba0843d2be2dfb143840348c_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_8fc77f17ba0843d2be2dfb143840348c, gFld("Entities", "Content/Sub_8fc77f17ba0843d2be2dfb143840348c_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_8fc77f17ba0843d2be2dfb143840348c, gFld("Attributes", "Content/Sub_8fc77f17ba0843d2be2dfb143840348c_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_8fc77f17ba0843d2be2dfb143840348c, gFld("Keys", "Content/Sub_8fc77f17ba0843d2be2dfb143840348c_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_8fc77f17ba0843d2be2dfb143840348c, gFld("Relationships", "Content/Sub_8fc77f17ba0843d2be2dfb143840348c_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_ccf1196f33964bd4918979840b10101f = insFld(Model_Node, gFld("SUBJECT TRIAL METRIC", "Content/Submodel_ccf1196f33964bd4918979840b10101f.htm"))
Submodel_ccf1196f33964bd4918979840b10101f.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_ccf1196f33964bd4918979840b10101f.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_ccf1196f33964bd4918979840b10101f, gLnk("R", "Model Image", "Content/Submodel_ccf1196f33964bd4918979840b10101f_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_ccf1196f33964bd4918979840b10101f, gFld("Entities", "Content/Sub_ccf1196f33964bd4918979840b10101f_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_ccf1196f33964bd4918979840b10101f, gFld("Attributes", "Content/Sub_ccf1196f33964bd4918979840b10101f_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_ccf1196f33964bd4918979840b10101f, gFld("Keys", "Content/Sub_ccf1196f33964bd4918979840b10101f_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_ccf1196f33964bd4918979840b10101f, gFld("Relationships", "Content/Sub_ccf1196f33964bd4918979840b10101f_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
{
Submodel_de4e479afec14e9680ed408bfa7b0ab8 = insFld(Model_Node, gFld("TEST SUBJECT PAIR METRIC", "Content/Submodel_de4e479afec14e9680ed408bfa7b0ab8.htm"))
Submodel_de4e479afec14e9680ed408bfa7b0ab8.iconSrc = ICONPATH + "Gif/submodel.gif"
Submodel_de4e479afec14e9680ed408bfa7b0ab8.iconSrcClosed = ICONPATH + "Gif/submodel.gif"
SubmodelImgNode = insDoc(Submodel_de4e479afec14e9680ed408bfa7b0ab8, gLnk("R", "Model Image", "Content/Submodel_de4e479afec14e9680ed408bfa7b0ab8_img.htm"))
SubmodelImgNode.iconSrc = ICONPATH + "Gif/image.gif"
SubmodelImgNode.altTxt = "Model Image"
EntityFolder = insFld(Submodel_de4e479afec14e9680ed408bfa7b0ab8, gFld("Entities", "Content/Sub_de4e479afec14e9680ed408bfa7b0ab8_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_de4e479afec14e9680ed408bfa7b0ab8, gFld("Attributes", "Content/Sub_de4e479afec14e9680ed408bfa7b0ab8_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_de4e479afec14e9680ed408bfa7b0ab8, gFld("Keys", "Content/Sub_de4e479afec14e9680ed408bfa7b0ab8_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_de4e479afec14e9680ed408bfa7b0ab8, gFld("Relationships", "Content/Sub_de4e479afec14e9680ed408bfa7b0ab8_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
Model_Node = insFld(Diag_Node, gFld("Physical", "Content/Model_6c4dd2033cb24eb3a17b77bc3510000d.htm"))
Model_Node.iconSrc = ICONPATH + "Gif/dimensionalmodel.gif"
Model_Node.iconSrcClosed = ICONPATH + "Gif/dimensionalmodel.gif"
{
Submodel_6bd14c9f23e047629ebdc5267bf65d1b = insFld(Model_Node, gFld("Main Model", "Content/Submodel_6bd14c9f23e047629ebdc5267bf65d1b.htm"))
Submodel_6bd14c9f23e047629ebdc5267bf65d1b.iconSrc = ICONPATH + "Gif/grnfldr.gif"
Submodel_6bd14c9f23e047629ebdc5267bf65d1b.iconSrcClosed = ICONPATH + "Gif/grnfldr.gif"
EntityFolder = insFld(Submodel_6bd14c9f23e047629ebdc5267bf65d1b, gFld("Tables", "Content/Sub_6bd14c9f23e047629ebdc5267bf65d1b_EntFrame.htm"))
EntityFolder.iconSrc = ICONPATH + "Gif/entfldr.gif"
EntityFolder.iconSrcClosed = ICONPATH + "Gif/entfldr.gif"
AttrFolder = insFld(Submodel_6bd14c9f23e047629ebdc5267bf65d1b, gFld("Columns", "Content/Sub_6bd14c9f23e047629ebdc5267bf65d1b_AttrFrame.htm"))
AttrFolder.iconSrc = ICONPATH + "Gif/attr.gif"
AttrFolder.iconSrcClosed = ICONPATH + "Gif/attr.gif"
IndexFolder = insFld(Submodel_6bd14c9f23e047629ebdc5267bf65d1b, gFld("Indexes", "Content/Sub_6bd14c9f23e047629ebdc5267bf65d1b_IdxFrame.htm"))
IndexFolder.iconSrc = ICONPATH + "Gif/index.gif"
IndexFolder.iconSrcClosed = ICONPATH + "Gif/index.gif"
RelFolder = insFld(Submodel_6bd14c9f23e047629ebdc5267bf65d1b, gFld("Foreign Keys", "Content/Sub_6bd14c9f23e047629ebdc5267bf65d1b_RelFrame.htm"))
RelFolder.iconSrc = ICONPATH + "Gif/relfldr.gif"
RelFolder.iconSrcClosed = ICONPATH + "Gif/relfldr.gif"
}
}
