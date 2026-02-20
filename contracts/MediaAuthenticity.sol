// SPDX-License-Identifier: MIT
pragma solidity ^0.8.28;

contract MediaAuthenticity {
    struct MediaRecord {
        string mediaID;    
        string nlpLabel;   
        uint256 confidence; 
        address verifiedBy; 
        uint256 timestamp;
    }

    mapping(string => MediaRecord) public registry;

    event DetectionLogged(string mediaID, string label, uint256 score);

    function recordDetection(string memory _id, string memory _label, uint256 _score) public {
        registry[_id] = MediaRecord(_id, _label, _score, msg.sender, block.timestamp);
        emit DetectionLogged(_id, _label, _score);
    }

    // THIS IS THE MISSING FUNCTION THAT CAUSED THE ERROR
    function getRecord(string memory _id) public view returns (MediaRecord memory) {
        return registry[_id];
    }
}